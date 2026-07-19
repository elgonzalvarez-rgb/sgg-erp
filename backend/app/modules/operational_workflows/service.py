from __future__ import annotations

from uuid import uuid4

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestException, ConflictException
from app.models.usuario import Usuario
from app.modules.activity.service import ActivityService
from app.modules.receptions.constants import ReceptionStatus
from app.modules.receptions.service import ReceptionService
from app.modules.scheduling.models import ScheduleEvent
from app.modules.scheduling.service import SchedulingService
from app.modules.operational_workflows.schemas import ReceptionOperationalFlowCreate


class ReceptionOperationalWorkflowService:
    """Ejecuta Recepción -> OT -> Agenda en una sola transacción."""

    def __init__(self, db: Session):
        self.db = db
        self.receptions = ReceptionService(db)
        self.scheduling = SchedulingService(db)

    def execute(
        self,
        reception_id: int,
        data: ReceptionOperationalFlowCreate,
        current_user: Usuario,
    ) -> dict:
        correlation_id = str(uuid4())
        reception = self.receptions.get(reception_id)

        if reception.estado == ReceptionStatus.CANCELLED.value or not reception.active:
            raise BadRequestException(
                "No se puede programar una recepción cancelada o inactiva."
            )

        created_work_order = False
        created_schedule_event = False

        try:
            if reception.orden_trabajo_id is None:
                if not data.create_work_order:
                    raise BadRequestException(
                        "La recepción no tiene OT. Activa create_work_order para continuar."
                    )
                work_order = self.receptions._generate_work_order(reception)
                created_work_order = True
            else:
                work_order = reception.orden_trabajo
                if work_order is None:
                    work_order = self.receptions.repository.get_work_order(
                        reception.orden_trabajo_id
                    )

            if work_order is None or work_order.id is None:
                raise RuntimeError("No fue posible resolver la orden de trabajo.")

            uid = f"reception-{reception.id}"
            event = self.scheduling.repo.event_by_uid(uid)
            before = None

            if event is None:
                event = ScheduleEvent(
                    client_uid=uid,
                    created_by_id=current_user.id,
                    updated_by_id=current_user.id,
                )
                self.db.add(event)
                created_schedule_event = True
            else:
                before = self.scheduling._snapshot(event)

            vehicle = reception.vehiculo
            client = reception.cliente
            vehicle_label = None
            if vehicle is not None:
                vehicle_label = " ".join(
                    part for part in [vehicle.patente, vehicle.marca, vehicle.modelo] if part
                )

            event.title = f"{work_order.numero_ot} · {reception.motivo_ingreso[:120]}"
            event.event_type = "ORDEN_TRABAJO"
            event.status = "PROGRAMADA"
            event.start_at = data.start_at
            event.end_at = data.end_at
            event.estimated_hours = max(
                0.25,
                (data.end_at - data.start_at).total_seconds() / 3600,
            )
            event.client_id = reception.cliente_id
            event.vehicle_id = reception.vehiculo_id
            event.reception_id = reception.id
            event.work_order_id = work_order.id
            event.mechanic_resource_id = data.mechanic_resource_id
            event.bay_resource_id = data.bay_resource_id
            event.lift_resource_id = data.lift_resource_id
            event.client_name = client.nombre if client is not None else None
            event.vehicle_label = vehicle_label
            event.responsible = data.responsible
            event.notes = self._notes(data.notes, correlation_id)
            event.active = True
            event.updated_by_id = current_user.id
            event.version = (event.version or 0) + 1

            self.db.flush()
            self.scheduling._assert_conflict_free(event, event.id)
            self.scheduling.repo.add_history(
                event.id,
                "CREATED_BY_RECEPTION_WORKFLOW"
                if created_schedule_event
                else "UPDATED_BY_RECEPTION_WORKFLOW",
                current_user.id,
                before,
                self.scheduling._snapshot(event),
            )

            activity = ActivityService(self.db)
            activity.record(
                entity_type="recepciones",
                entity_id=reception.id,
                action="FLUJO_OPERATIVO",
                current_user=current_user,
                description="Recepción integrada con OT y programación del taller.",
                correlation_id=correlation_id,
                details={
                    "reception_number": reception.numero,
                    "work_order_id": work_order.id,
                    "work_order_number": work_order.numero_ot,
                    "schedule_event_id": event.id,
                    "created_work_order": created_work_order,
                    "created_schedule_event": created_schedule_event,
                },
            )
            activity.record(
                entity_type="ordenes_trabajo",
                entity_id=work_order.id,
                action="VINCULADA_AGENDA",
                current_user=current_user,
                description="Orden de trabajo vinculada a la programación del taller.",
                correlation_id=correlation_id,
                details={"reception_id": reception.id, "schedule_event_id": event.id},
            )
            activity.record(
                entity_type="schedule_events",
                entity_id=event.id,
                action="PROGRAMADA",
                current_user=current_user,
                description="Actividad programada mediante flujo integrado.",
                correlation_id=correlation_id,
                details={"reception_id": reception.id, "work_order_id": work_order.id},
            )
            self.db.commit()
            self.db.refresh(reception)
            self.db.refresh(work_order)
            self.db.refresh(event)

        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictException(
                "El flujo operativo encontró un conflicto de integridad.",
                details={"correlation_id": correlation_id},
            ) from exc
        except Exception:
            self.db.rollback()
            raise

        return {
            "correlation_id": correlation_id,
            "reception_id": reception.id,
            "reception_number": reception.numero,
            "work_order_id": work_order.id,
            "work_order_number": work_order.numero_ot,
            "schedule_event_id": event.id,
            "schedule_event_uid": event.client_uid,
            "schedule_status": event.status,
            "created_work_order": created_work_order,
            "created_schedule_event": created_schedule_event,
        }

    @staticmethod
    def _notes(notes: str | None, correlation_id: str) -> str:
        base = (notes or "").strip()
        marker = f"Flujo integrado SGG · correlation_id={correlation_id}"
        return f"{base}\n{marker}".strip()
