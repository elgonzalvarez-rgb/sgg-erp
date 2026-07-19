from __future__ import annotations

from datetime import datetime
import json

from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestException, NotFoundException
from app.models.ejecucion_ot import EjecucionOT
from app.models.historial_ot import HistorialOT
from app.models.mano_obra_ot import ManoObraOT
from app.models.orden_trabajo import OrdenTrabajo
from app.models.repuesto_ot import RepuestoOT
from app.models.usuario import Usuario
from app.modules.work_orders.constants import (
    ALLOWED_TRANSITIONS,
    COMMENT_REQUIRED_STATUSES,
    TERMINAL_STATUSES,
    WorkOrderStatus,
)
from app.modules.work_orders.repository import WorkOrderRepository
from app.modules.quotes.constants import QuoteStatus
from app.services.repuesto_service import RepuestoService
from app.core.client_policies import is_ecoser
from app.modules.work_orders.schemas import (
    DiscountUpdate,
    LaborCreate,
    PartCreate,
    WorkOrderAssignMechanic,
    WorkOrderChangeStatus,
    WorkOrderDiagnosisUpdate,
    ExecutionComment,
    TechnicalLogCreate,
    TechnicalClosureUpdate,
    FinancialClosureUpdate,
)
from app.modules.receptions.models import ReceptionPhoto


class WorkOrderService:
    TAX_RATE = 0.19

    def __init__(self, db: Session, current_user: Usuario | None = None):
        self.db = db
        self.repository = WorkOrderRepository(db)
        self.current_user = current_user

    def list(self, **filters):
        if self._is_mechanic():
            filters["visible_mechanic_id"] = self.current_user.id
        return self.repository.list(**filters)

    def get(self, work_order_id: int) -> OrdenTrabajo:
        work_order = self.repository.get(work_order_id)
        if work_order is None:
            raise NotFoundException("Orden de trabajo", work_order_id)
        if (
            self._is_mechanic()
            and work_order.mecanico_id not in (None, self.current_user.id)
        ):
            raise NotFoundException("Orden de trabajo", work_order_id)
        return work_order

    def claim(self, work_order_id: int) -> OrdenTrabajo:
        if not self._is_mechanic():
            raise BadRequestException("Solo un usuario con rol Técnico puede tomar un trabajo.")
        work_order = self.repository.get_for_claim(work_order_id)
        if work_order is None:
            raise NotFoundException("Orden de trabajo", work_order_id)
        if work_order.mecanico_id == self.current_user.id:
            return work_order
        if work_order.mecanico_id is not None:
            raise BadRequestException("La recepción ya fue tomada por otro mecánico.")
        if work_order.estado in TERMINAL_STATUSES or (
            is_ecoser(work_order.cliente)
            and work_order.estado == WorkOrderStatus.COMPLETED.value
        ):
            raise BadRequestException("La OT ya está cerrada y no puede tomarse.")
        work_order.mecanico_id = self.current_user.id
        previous_status = work_order.estado
        if is_ecoser(work_order.cliente):
            work_order.estado = WorkOrderStatus.IN_REPAIR.value
        self._history(
            work_order,
            self.current_user,
            action="TRABAJO_TOMADO",
            comment=f"Recepción tomada por {self.current_user.nombre}.",
        )
        if work_order.estado != previous_status:
            self._history(
                work_order,
                self.current_user,
                action="CAMBIO_ESTADO_AUTOMATICO",
                previous_status=previous_status,
                new_status=work_order.estado,
                comment="Trabajo interno Ecoser iniciado por el Técnico.",
            )
        self.db.commit()
        return self.repository.refresh(work_order)

    def list_mechanics(self):
        return self.repository.list_mechanics()

    def transitions(self, work_order_id: int) -> dict:
        work_order = self.get(work_order_id)
        current = work_order.estado
        allowed_set = set(ALLOWED_TRANSITIONS.get(current, set()))
        if is_ecoser(work_order.cliente):
            ecoser_transitions = {
                WorkOrderStatus.RECEPTION.value: {WorkOrderStatus.IN_REPAIR.value, WorkOrderStatus.CANCELLED.value},
                WorkOrderStatus.DIAGNOSIS.value: {WorkOrderStatus.IN_REPAIR.value, WorkOrderStatus.CANCELLED.value},
                WorkOrderStatus.IN_REPAIR.value: {WorkOrderStatus.QUALITY_CONTROL.value, WorkOrderStatus.CANCELLED.value},
                WorkOrderStatus.QUALITY_CONTROL.value: {WorkOrderStatus.IN_REPAIR.value, WorkOrderStatus.COMPLETED.value},
            }
            allowed_set = ecoser_transitions.get(current, set())
        if self._is_mechanic():
            allowed_set = set()
        allowed = sorted(allowed_set)

        terminal = current in TERMINAL_STATUSES or (
            is_ecoser(work_order.cliente) and current == WorkOrderStatus.COMPLETED.value
        )

        return {
            "current_status": current,
            "allowed_statuses": allowed,
            "terminal": terminal,
            "editable": (
                not terminal
                and (not self._is_mechanic() or work_order.mecanico_id == self.current_user.id)
            ),
            "comment_required_statuses": sorted(COMMENT_REQUIRED_STATUSES),
            "requirements": {
                status: self._transition_requirements(work_order, status)
                for status in allowed
            },
        }

    def assign_mechanic(
        self,
        work_order_id: int,
        data: WorkOrderAssignMechanic,
        current_user: Usuario,
    ) -> OrdenTrabajo:
        self.current_user = current_user
        if self._is_mechanic():
            raise BadRequestException("Un mecánico no puede reasignar trabajos. Debe usar Tomar recepción.")
        work_order = self.get(work_order_id)
        self._ensure_editable(work_order)

        previous_mechanic = work_order.mecanico
        previous_id = work_order.mecanico_id

        mechanic = None
        if data.mecanico_id is not None:
            mechanic = self.repository.get_available_mechanic(data.mecanico_id)
            if mechanic is None:
                raise BadRequestException(
                    "El usuario seleccionado no está disponible o no posee el rol Técnico."
                )

        new_id = mechanic.id if mechanic else None
        if previous_id == new_id:
            raise BadRequestException(
                "La orden ya tiene esa asignación de mecánico."
            )

        work_order.mecanico_id = new_id
        self._history(
            work_order,
            current_user,
            action="ASIGNACION_MECANICO",
            comment=data.comentario
            or self._mechanic_comment(previous_mechanic, mechanic),
        )

        self.db.commit()
        return self.repository.refresh(work_order)

    def change_status(
        self,
        work_order_id: int,
        data: WorkOrderChangeStatus,
        current_user: Usuario,
    ) -> OrdenTrabajo:
        self.current_user = current_user
        work_order = self.get(work_order_id)
        self._ensure_mechanic_assignment(work_order)
        if self._is_mechanic():
            raise BadRequestException(
                "El Técnico no aprueba ni cierra estados. Debe finalizar el trabajo y enviarlo al Supervisor."
            )
        previous = work_order.estado
        new_status = data.estado.value

        if previous in TERMINAL_STATUSES or (
            is_ecoser(work_order.cliente) and previous == WorkOrderStatus.COMPLETED.value
        ):
            raise BadRequestException(
                f"La OT está en estado terminal '{previous}' y no admite nuevos cambios."
            )

        if previous == new_status:
            raise BadRequestException("La OT ya se encuentra en ese estado.")

        allowed = set(ALLOWED_TRANSITIONS.get(previous, set()))
        if is_ecoser(work_order.cliente):
            allowed = {
                WorkOrderStatus.RECEPTION.value: {WorkOrderStatus.IN_REPAIR.value, WorkOrderStatus.CANCELLED.value},
                WorkOrderStatus.DIAGNOSIS.value: {WorkOrderStatus.IN_REPAIR.value, WorkOrderStatus.CANCELLED.value},
                WorkOrderStatus.IN_REPAIR.value: {WorkOrderStatus.QUALITY_CONTROL.value, WorkOrderStatus.CANCELLED.value},
                WorkOrderStatus.QUALITY_CONTROL.value: {WorkOrderStatus.IN_REPAIR.value, WorkOrderStatus.COMPLETED.value},
            }.get(previous, set())
        if new_status not in allowed:
            raise BadRequestException(
                f"No se permite cambiar la OT desde '{previous}' a '{new_status}'.",
                details={"allowed_statuses": sorted(allowed)},
            )

        comment = (data.comentario or "").strip()
        if new_status in COMMENT_REQUIRED_STATUSES and len(comment) < 5:
            raise BadRequestException(
                f"Debes informar un comentario de al menos 5 caracteres para cambiar a '{new_status}'."
            )

        missing = self._transition_requirements(work_order, new_status)
        if missing:
            raise BadRequestException(
                "La OT no cumple los requisitos para realizar este cambio de estado.",
                details={
                    "target_status": new_status,
                    "missing_requirements": missing,
                },
            )

        work_order.estado = new_status

        if new_status == WorkOrderStatus.DELIVERED.value:
            work_order.fecha_salida = datetime.utcnow()

        self._history(
            work_order,
            current_user,
            action="CAMBIO_ESTADO",
            previous_status=previous,
            new_status=new_status,
            comment=comment or None,
        )

        self.db.commit()
        return self.repository.refresh(work_order)

    def update_diagnosis(
        self,
        work_order_id: int,
        data: WorkOrderDiagnosisUpdate,
        current_user: Usuario,
    ) -> OrdenTrabajo:
        self.current_user = current_user
        work_order = self.get(work_order_id)
        self._ensure_editable(work_order)

        previous_diagnosis = (work_order.diagnostico or "").strip()
        previous_observations = (work_order.observaciones or "").strip()
        new_diagnosis = data.diagnostico
        new_observations = data.observaciones or ""

        diagnosis_changed = previous_diagnosis != new_diagnosis
        observations_changed = previous_observations != new_observations

        if not diagnosis_changed and not observations_changed:
            raise BadRequestException(
                "No existen cambios en el diagnóstico ni en las observaciones."
            )

        work_order.diagnostico = new_diagnosis
        work_order.observaciones = data.observaciones

        changed_fields: list[str] = []
        if diagnosis_changed:
            changed_fields.append("diagnóstico")
        if observations_changed:
            changed_fields.append("observaciones")

        self._history(
            work_order,
            current_user,
            action="DIAGNOSTICO_ACTUALIZADO",
            comment="Se actualizaron: " + " y ".join(changed_fields) + ".",
        )

        self.db.commit()
        return self.repository.refresh(work_order)

    def add_labor(
        self,
        work_order_id: int,
        data: LaborCreate,
        current_user: Usuario,
    ) -> OrdenTrabajo:
        self.current_user = current_user
        work_order = self.get(work_order_id)
        self._ensure_editable(work_order)

        mechanic = self.repository.get_available_mechanic(data.mecanico_id)
        if mechanic is None:
            raise BadRequestException(
                "El usuario seleccionado no está disponible o no posee el rol Técnico."
            )

        internal = is_ecoser(work_order.cliente)
        hourly_rate = 0 if internal else data.valor_hora
        subtotal = round(data.horas * hourly_rate, 2)
        self.repository.add_labor(
            ManoObraOT(
                orden_id=work_order.id,
                mecanico_id=mechanic.id,
                descripcion=data.descripcion,
                horas=data.horas,
                valor_hora=hourly_rate,
                subtotal=subtotal,
            )
        )

        self._history(
            work_order,
            current_user,
            action="MANO_OBRA_AGREGADA",
            comment=f"{data.descripcion}: {data.horas} h.",
        )

        self.db.flush()
        self._recalculate(work_order)
        self.db.commit()
        return self.repository.refresh(work_order)

    def delete_labor(
        self,
        work_order_id: int,
        item_id: int,
        current_user: Usuario,
    ) -> OrdenTrabajo:
        self.current_user = current_user
        work_order = self.get(work_order_id)
        self._ensure_editable(work_order)

        item = self.repository.get_labor(item_id)
        if item is None or item.orden_id != work_order.id:
            raise NotFoundException("Mano de obra", item_id)

        description = item.descripcion
        self.repository.delete(item)
        self.db.flush()

        self._history(
            work_order,
            current_user,
            action="MANO_OBRA_ELIMINADA",
            comment=description,
        )

        self._recalculate(work_order)
        self.db.commit()
        return self.repository.refresh(work_order)

    def add_part(
        self,
        work_order_id: int,
        data: PartCreate,
        current_user: Usuario,
    ) -> OrdenTrabajo:
        self.current_user = current_user
        work_order = self.get(work_order_id)
        self._ensure_editable(work_order)

        inventory_item = None
        if data.reservation_id is not None:
            from app.modules.inventory_integration.service import InventoryIntegrationService
            reservation, _ = InventoryIntegrationService(self.db).consume(
                data.reservation_id,
                current_user.id,
                expected_order_id=work_order.id,
                commit=False,
            )
            data.repuesto_id = reservation.spare_part_id
            inventory_item = RepuestoService(self.db).obtener(reservation.spare_part_id)
        elif data.repuesto_id is not None:
            inventory_item = RepuestoService(self.db).consume_for_order(
                data.repuesto_id,
                data.cantidad,
                work_order.id,
                current_user,
            )

        unit_price = 0 if is_ecoser(work_order.cliente) else data.precio
        total = round(data.cantidad * unit_price, 2)
        self.repository.add_part(
            RepuestoOT(
                orden_id=work_order.id,
                repuesto_id=data.repuesto_id,
                descripcion=(inventory_item.nombre if inventory_item else data.descripcion),
                cantidad=data.cantidad,
                precio=unit_price,
                total=total,
            )
        )

        self._history(
            work_order,
            current_user,
            action="REPUESTO_AGREGADO",
            comment=f"{data.descripcion}: {data.cantidad} unidad(es).",
        )

        self.db.flush()
        self._recalculate(work_order)
        self.db.commit()
        return self.repository.refresh(work_order)

    def delete_part(
        self,
        work_order_id: int,
        item_id: int,
        current_user: Usuario,
    ) -> OrdenTrabajo:
        self.current_user = current_user
        work_order = self.get(work_order_id)
        self._ensure_editable(work_order)

        item = self.repository.get_part(item_id)
        if item is None or item.orden_id != work_order.id:
            raise NotFoundException("Repuesto", item_id)

        description = item.descripcion or "Repuesto"
        if item.repuesto_id is not None:
            RepuestoService(self.db).reverse_order_consumption(
                item.repuesto_id,
                float(item.cantidad or 0),
                work_order.id,
                current_user,
            )
            from app.modules.inventory_integration.service import InventoryIntegrationService
            InventoryIntegrationService(self.db).mark_returned(
                work_order.id,
                item.repuesto_id,
                float(item.cantidad or 0),
            )
        self.repository.delete(item)
        self.db.flush()

        self._history(
            work_order,
            current_user,
            action="REPUESTO_ELIMINADO",
            comment=description,
        )

        self._recalculate(work_order)
        self.db.commit()
        return self.repository.refresh(work_order)

    def update_discount(
        self,
        work_order_id: int,
        data: DiscountUpdate,
        current_user: Usuario,
    ) -> OrdenTrabajo:
        self.current_user = current_user
        work_order = self.get(work_order_id)
        self._ensure_editable(work_order)

        if is_ecoser(work_order.cliente):
            raise BadRequestException(
                "Las OT internas de Ecoser no utilizan descuentos ni valores comerciales."
            )

        work_order.descuento = round(data.descuento, 2)
        self._recalculate(work_order)

        self._history(
            work_order,
            current_user,
            action="DESCUENTO_ACTUALIZADO",
            comment=f"Descuento: {work_order.descuento:.2f}",
        )

        self.db.commit()
        return self.repository.refresh(work_order)


    def execution_summary(self, work_order_id: int):
        self.get(work_order_id)
        sessions = self.repository.list_execution_sessions(work_order_id)
        now = datetime.utcnow()

        def serialize(item):
            total = int(item.segundos_acumulados or 0)
            if item.estado == "EN_CURSO" and item.iniciado_en:
                total += max(int((now - item.iniciado_en).total_seconds()), 0)
            return {
                "id": item.id,
                "estado": item.estado,
                "iniciado_en": item.iniciado_en,
                "pausado_en": item.pausado_en,
                "finalizado_en": item.finalizado_en,
                "segundos_acumulados": int(item.segundos_acumulados or 0),
                "segundos_totales": total,
                "comentario": item.comentario,
                "mecanico": item.mecanico,
                "iniciado_por": item.iniciado_por,
            }

        serialized = [serialize(item) for item in sessions]
        active = next((item for item in serialized if item["estado"] in {"EN_CURSO", "PAUSADA"}), None)
        return {
            "active": active,
            "sessions": serialized,
            "total_seconds": sum(item["segundos_totales"] for item in serialized),
        }

    def start_execution(self, work_order_id: int, data: ExecutionComment, current_user: Usuario):
        self.current_user = current_user
        work_order = self.get(work_order_id)
        self._ensure_editable(work_order)
        if work_order.estado != WorkOrderStatus.IN_REPAIR.value:
            raise BadRequestException(
                "La OT debe estar en 'En reparación' para iniciar el trabajo.",
                details={
                    "code": "WORK_ORDER_NOT_READY_FOR_EXECUTION",
                    "current_status": work_order.estado,
                    "required_status": WorkOrderStatus.IN_REPAIR.value,
                },
            )
        if (
            not is_ecoser(work_order.cliente)
            and work_order.presupuesto_estado != QuoteStatus.APPROVED.value
        ):
            raise BadRequestException(
                "La OT requiere una cotización aprobada antes de iniciar el trabajo.",
                details={
                    "code": "APPROVED_QUOTE_REQUIRED",
                    "quote_status": work_order.presupuesto_estado,
                },
            )
        if work_order.mecanico_id is None:
            raise BadRequestException("Debes asignar un mecánico antes de iniciar el trabajo.")
        if self.repository.get_active_execution(work_order_id) is not None:
            raise BadRequestException("La OT ya posee una ejecución activa o pausada.")

        other_active = self.db.query(EjecucionOT).filter(
            EjecucionOT.mecanico_id == work_order.mecanico_id,
            EjecucionOT.estado == "EN_CURSO",
            EjecucionOT.orden_id != work_order.id,
        ).first()
        if other_active is not None:
            raise BadRequestException(
                "El mecánico ya tiene otra OT en ejecución. Debes pausarla y crear una nueva recepción para aprobación del jefe de taller.",
                details={"code": "MECHANIC_HAS_ACTIVE_WORK", "active_work_order_id": other_active.orden_id},
            )

        execution = EjecucionOT(
            orden_id=work_order.id,
            mecanico_id=work_order.mecanico_id,
            iniciado_por_id=current_user.id,
            estado="EN_CURSO",
            iniciado_en=datetime.utcnow(),
            comentario=data.comentario,
        )
        self.repository.add_execution(execution)
        self._history(work_order, current_user, action="TRABAJO_INICIADO", comment=data.comentario)
        self.db.commit()
        return self.execution_summary(work_order_id)

    def pause_execution(self, work_order_id: int, data: ExecutionComment, current_user: Usuario):
        self.current_user = current_user
        work_order = self.get(work_order_id)
        self._ensure_mechanic_assignment(work_order)
        execution = self.repository.get_active_execution(work_order_id)
        if execution is None or execution.estado != "EN_CURSO":
            raise BadRequestException("No existe una ejecución en curso para pausar.")
        now = datetime.utcnow()
        execution.segundos_acumulados = int(execution.segundos_acumulados or 0) + max(int((now - execution.iniciado_en).total_seconds()), 0)
        execution.estado = "PAUSADA"
        execution.pausado_en = now
        if data.comentario:
            execution.comentario = data.comentario
        self._history(work_order, current_user, action="TRABAJO_PAUSADO", comment=data.comentario)
        self.db.commit()
        return self.execution_summary(work_order_id)

    def resume_execution(self, work_order_id: int, data: ExecutionComment, current_user: Usuario):
        self.current_user = current_user
        work_order = self.get(work_order_id)
        self._ensure_mechanic_assignment(work_order)
        execution = self.repository.get_active_execution(work_order_id)
        if execution is None or execution.estado != "PAUSADA":
            raise BadRequestException("No existe una ejecución pausada para reanudar.")
        execution.estado = "EN_CURSO"
        execution.iniciado_en = datetime.utcnow()
        execution.pausado_en = None
        if data.comentario:
            execution.comentario = data.comentario
        self._history(work_order, current_user, action="TRABAJO_REANUDADO", comment=data.comentario)
        self.db.commit()
        return self.execution_summary(work_order_id)

    def finish_execution(self, work_order_id: int, data: ExecutionComment, current_user: Usuario):
        self.current_user = current_user
        work_order = self.get(work_order_id)
        self._ensure_mechanic_assignment(work_order)
        execution = self.repository.get_active_execution(work_order_id)
        if execution is None:
            raise BadRequestException("No existe una ejecución activa para finalizar.")
        if is_ecoser(work_order.cliente):
            if not (work_order.diagnostico or "").strip():
                raise BadRequestException("Registra el diagnóstico antes de enviar el trabajo al Supervisor.")
            if not (work_order.mano_obra or work_order.repuestos):
                raise BadRequestException("Registra el trabajo realizado o los materiales utilizados.")
        now = datetime.utcnow()
        if execution.estado == "EN_CURSO":
            execution.segundos_acumulados = int(execution.segundos_acumulados or 0) + max(int((now - execution.iniciado_en).total_seconds()), 0)
        execution.estado = "FINALIZADA"
        execution.finalizado_en = now
        execution.pausado_en = None
        if data.comentario:
            execution.comentario = data.comentario
        self._history(work_order, current_user, action="TRABAJO_FINALIZADO", comment=data.comentario)
        if is_ecoser(work_order.cliente):
            previous_status = work_order.estado
            work_order.estado = WorkOrderStatus.QUALITY_CONTROL.value
            self._history(
                work_order,
                current_user,
                action="ENVIADO_A_SUPERVISOR",
                previous_status=previous_status,
                new_status=work_order.estado,
                comment=data.comentario or "Trabajo técnico enviado a revisión.",
            )
        self.db.commit()
        return self.execution_summary(work_order_id)

    def add_technical_log(self, work_order_id: int, data: TechnicalLogCreate, current_user: Usuario):
        self.current_user = current_user
        work_order = self.get(work_order_id)
        self._ensure_editable(work_order)
        self._history(work_order, current_user, action="BITACORA_TECNICA", comment=data.comentario)
        self.db.commit()
        return self.repository.refresh(work_order)

    def technical_closure(self, work_order_id: int) -> dict:
        work_order = self.get(work_order_id)
        try:
            checklist = json.loads(work_order.cierre_checklist or "{}")
        except (TypeError, ValueError):
            checklist = {}
        final_photos = 0
        reception = work_order.recepcion_inteligente
        if reception is not None:
            final_photos = self.db.query(ReceptionPhoto).filter(
                ReceptionPhoto.reception_id == reception.id,
                ReceptionPhoto.stage == "FINAL",
            ).count()
        return {
            "checklist": checklist,
            "resultado": work_order.cierre_resultado,
            "trabajo_realizado": work_order.cierre_trabajo_realizado,
            "recomendaciones": work_order.cierre_recomendaciones,
            "pendientes": work_order.cierre_pendientes,
            "recibido_por": work_order.cierre_recibido_por,
            "estado": work_order.cierre_estado or "BORRADOR",
            "enviado_en": work_order.cierre_enviado_en,
            "revisado_en": work_order.cierre_revisado_en,
            "comentario_supervisor": work_order.cierre_comentario_supervisor,
            "fotos_finales": final_photos,
            "bloqueado": work_order.cierre_estado == "APROBADO",
        }

    def save_technical_closure(self, work_order_id: int, data: TechnicalClosureUpdate, current_user: Usuario) -> dict:
        self.current_user = current_user
        work_order = self.get(work_order_id)
        self._ensure_mechanic_assignment(work_order)
        if work_order.cierre_estado == "APROBADO":
            raise BadRequestException("El cierre está aprobado y bloqueado. Solo el Administrador puede reabrirlo.")
        work_order.cierre_checklist = json.dumps(data.checklist, ensure_ascii=False)
        work_order.cierre_resultado = data.resultado.strip()
        work_order.cierre_trabajo_realizado = data.trabajo_realizado.strip()
        work_order.cierre_recomendaciones = (data.recomendaciones or "").strip() or None
        work_order.cierre_pendientes = (data.pendientes or "").strip() or None
        work_order.cierre_recibido_por = (data.recibido_por or "").strip() or None
        work_order.cierre_estado = "BORRADOR"
        self._history(work_order, current_user, action="CIERRE_TECNICO_GUARDADO", comment="Borrador de cierre técnico actualizado.")
        self.db.commit()
        return self.technical_closure(work_order_id)

    def submit_technical_closure(self, work_order_id: int, current_user: Usuario) -> dict:
        self.current_user = current_user
        work_order = self.get(work_order_id)
        self._ensure_mechanic_assignment(work_order)
        closure = self.technical_closure(work_order_id)
        required_checks = {"area_limpia", "protecciones", "prueba_funcional", "sin_fugas", "herramientas_retiradas"}
        if not required_checks.issubset({key for key, checked in closure["checklist"].items() if checked}):
            raise BadRequestException("Completa todo el checklist final antes de enviar al Supervisor.")
        if not closure["resultado"] or not closure["trabajo_realizado"]:
            raise BadRequestException("Registra el resultado y el trabajo realizado.")
        if closure["fotos_finales"] < 1:
            raise BadRequestException("Agrega al menos una fotografía final del equipo.")
        execution = self.repository.get_active_execution(work_order_id)
        if execution is not None:
            now = datetime.utcnow()
            if execution.estado == "EN_CURSO":
                execution.segundos_acumulados = int(execution.segundos_acumulados or 0) + max(int((now - execution.iniciado_en).total_seconds()), 0)
            execution.estado = "FINALIZADA"
            execution.finalizado_en = now
            execution.pausado_en = None
        previous = work_order.estado
        work_order.estado = WorkOrderStatus.QUALITY_CONTROL.value
        work_order.cierre_estado = "PENDIENTE_REVISION"
        work_order.cierre_enviado_en = datetime.utcnow()
        self._history(work_order, current_user, action="CIERRE_ENVIADO_A_SUPERVISOR", previous_status=previous, new_status=work_order.estado, comment="Cierre técnico completo enviado a revisión.")
        self.db.commit()
        return self.technical_closure(work_order_id)

    def review_technical_closure(self, work_order_id: int, current_user: Usuario, approve: bool, comment: str | None) -> dict:
        self.current_user = current_user
        work_order = self.get(work_order_id)
        role = getattr(getattr(current_user, "role", None), "code", None)
        if role not in {"ADMIN", "SUPERVISOR"}:
            raise BadRequestException("Solo el Supervisor o Administrador puede revisar el cierre.")
        if work_order.cierre_estado != "PENDIENTE_REVISION":
            raise BadRequestException("El cierre no está pendiente de revisión.")
        previous = work_order.estado
        work_order.cierre_comentario_supervisor = (comment or "").strip() or None
        work_order.cierre_revisado_en = datetime.utcnow()
        work_order.cierre_revisado_por_id = current_user.id
        if approve:
            work_order.cierre_estado = "APROBADO"
            work_order.estado = WorkOrderStatus.COMPLETED.value
            action = "CIERRE_TECNICO_APROBADO_Y_BLOQUEADO"
        else:
            if len((comment or "").strip()) < 5:
                raise BadRequestException("Indica qué debe corregir el Técnico.")
            work_order.cierre_estado = "DEVUELTO"
            work_order.estado = WorkOrderStatus.IN_REPAIR.value
            action = "CIERRE_TECNICO_DEVUELTO"
        self._history(work_order, current_user, action=action, previous_status=previous, new_status=work_order.estado, comment=comment)
        self.db.commit()
        return self.technical_closure(work_order_id)

    def reopen_technical_closure(self, work_order_id: int, current_user: Usuario, reason: str) -> dict:
        self.current_user = current_user
        work_order = self.get(work_order_id)
        if getattr(getattr(current_user, "role", None), "code", None) != "ADMIN":
            raise BadRequestException("Solo el Administrador puede reabrir una OT aprobada.")
        if work_order.cierre_estado != "APROBADO":
            raise BadRequestException("La OT no posee un cierre aprobado para reabrir.")
        previous = work_order.estado
        work_order.cierre_estado = "DEVUELTO"
        work_order.estado = WorkOrderStatus.IN_REPAIR.value
        work_order.cierre_comentario_supervisor = reason.strip()
        self._history(work_order, current_user, action="CIERRE_TECNICO_REABIERTO", previous_status=previous, new_status=work_order.estado, comment=reason.strip())
        self.db.commit()
        return self.technical_closure(work_order_id)

    def financial_closure(self, work_order_id: int) -> dict:
        work_order = self.get(work_order_id)
        if is_ecoser(work_order.cliente):
            raise BadRequestException("Las OT internas de Ecoser no poseen cierre financiero.")
        total = round(float(work_order.total or 0), 2)
        paid = round(float(work_order.monto_pagado or 0), 2)
        return {
            "estado": work_order.financiera_estado or "PENDIENTE",
            "subtotal": float(work_order.subtotal or 0),
            "descuento": float(work_order.descuento or 0),
            "iva": float(work_order.iva or 0),
            "total": total,
            "monto_pagado": paid,
            "saldo": max(round(total - paid, 2), 0),
            "forma_pago": work_order.forma_pago,
            "documento_pago": work_order.documento_pago,
            "observaciones": work_order.financiera_observaciones,
            "cerrada_en": work_order.financiera_cerrada_en,
            "cerrada_por": work_order.financiera_cerrada_por,
            "bloqueado": work_order.financiera_estado == "CERRADO",
        }

    def save_financial_closure(self, work_order_id: int, data: FinancialClosureUpdate, current_user: Usuario) -> dict:
        self.current_user = current_user
        work_order = self.get(work_order_id)
        self._ensure_financial_role(current_user)
        if is_ecoser(work_order.cliente):
            raise BadRequestException("Las OT internas de Ecoser no generan cobro.")
        if work_order.financiera_estado == "CERRADO":
            raise BadRequestException("El cierre financiero está bloqueado. Solo puede reabrirse con auditoría.")
        if work_order.presupuesto_estado != QuoteStatus.APPROVED.value:
            raise BadRequestException("Se requiere una cotización aprobada antes de registrar el pago.")
        if data.monto_pagado > float(work_order.total or 0):
            raise BadRequestException("El monto pagado no puede superar el total de la OT.")
        work_order.monto_pagado = round(data.monto_pagado, 2)
        work_order.forma_pago = data.forma_pago.strip()
        work_order.documento_pago = (data.documento_pago or "").strip() or None
        work_order.financiera_observaciones = (data.observaciones or "").strip() or None
        work_order.financiera_estado = "PAGADO" if data.monto_pagado >= float(work_order.total or 0) else ("PAGO_PARCIAL" if data.monto_pagado > 0 else "PENDIENTE")
        self._history(work_order, current_user, action="PAGO_REGISTRADO", comment=f"Pago acumulado: {work_order.monto_pagado:.2f}; medio: {work_order.forma_pago}.")
        self.db.commit()
        return self.financial_closure(work_order_id)

    def close_financial(self, work_order_id: int, current_user: Usuario) -> dict:
        self.current_user = current_user
        work_order = self.get(work_order_id)
        self._ensure_financial_role(current_user)
        if work_order.cierre_estado != "APROBADO":
            raise BadRequestException("El Supervisor debe aprobar primero el cierre técnico.")
        if float(work_order.monto_pagado or 0) < float(work_order.total or 0):
            raise BadRequestException("La OT debe estar totalmente pagada antes del cierre financiero.")
        if work_order.financiera_estado == "CERRADO":
            return self.financial_closure(work_order_id)
        work_order.financiera_estado = "CERRADO"
        work_order.financiera_cerrada_en = datetime.utcnow()
        work_order.financiera_cerrada_por_id = current_user.id
        self._history(work_order, current_user, action="CIERRE_FINANCIERO_APROBADO_Y_BLOQUEADO", comment="Pago completo y cierre técnico aprobado.")
        self.db.commit()
        return self.financial_closure(work_order_id)

    def reopen_financial(self, work_order_id: int, current_user: Usuario, reason: str) -> dict:
        self.current_user = current_user
        work_order = self.get(work_order_id)
        if getattr(getattr(current_user, "role", None), "code", None) != "ADMIN":
            raise BadRequestException("Solo el Administrador puede reabrir un cierre financiero.")
        if work_order.financiera_estado != "CERRADO":
            raise BadRequestException("La OT no posee un cierre financiero bloqueado.")
        work_order.financiera_estado = "PAGADO" if float(work_order.monto_pagado or 0) >= float(work_order.total or 0) else "PAGO_PARCIAL"
        work_order.financiera_cerrada_en = None
        work_order.financiera_cerrada_por_id = None
        self._history(work_order, current_user, action="CIERRE_FINANCIERO_REABIERTO", comment=reason.strip())
        self.db.commit()
        return self.financial_closure(work_order_id)

    @staticmethod
    def _ensure_financial_role(current_user: Usuario) -> None:
        role = getattr(getattr(current_user, "role", None), "code", None)
        if role not in {"ADMIN", "SUPERVISOR"}:
            raise BadRequestException("Solo el Supervisor o Administrador gestiona el cierre financiero.")

    def _transition_requirements(
        self,
        work_order: OrdenTrabajo,
        target_status: str,
    ):
        missing = []

        if target_status in {
            WorkOrderStatus.DIAGNOSIS.value,
            WorkOrderStatus.IN_REPAIR.value,
            WorkOrderStatus.QUALITY_CONTROL.value,
        } and work_order.mecanico_id is None:
            missing.append("Asignar un mecánico responsable.")

        if target_status in {
            WorkOrderStatus.QUOTATION.value,
            WorkOrderStatus.WAITING_APPROVAL.value,
            WorkOrderStatus.IN_REPAIR.value,
            WorkOrderStatus.QUALITY_CONTROL.value,
            WorkOrderStatus.COMPLETED.value,
        } and not (work_order.diagnostico or "").strip():
            missing.append("Registrar el diagnóstico técnico.")

        if target_status == WorkOrderStatus.QUALITY_CONTROL.value:
            has_work = bool(work_order.mano_obra) or bool(work_order.repuestos)
            if not has_work:
                missing.append(
                    "Registrar al menos una mano de obra o un repuesto."
                )
            sessions = self.repository.list_execution_sessions(work_order.id)
            if any(item.estado in {"EN_CURSO", "PAUSADA"} for item in sessions):
                missing.append("Finalizar la ejecución activa antes del control de calidad.")
            if not any(item.estado == "FINALIZADA" for item in sessions):
                missing.append("Registrar y finalizar al menos una ejecución de trabajo.")

        if target_status == WorkOrderStatus.COMPLETED.value:
            if work_order.estado != WorkOrderStatus.QUALITY_CONTROL.value:
                missing.append("La OT debe pasar por Control de calidad.")

        return missing

    def _ensure_editable(self, work_order: OrdenTrabajo) -> None:
        self._ensure_mechanic_assignment(work_order)
        if work_order.estado in TERMINAL_STATUSES or (
            is_ecoser(work_order.cliente)
            and work_order.estado == WorkOrderStatus.COMPLETED.value
        ):
            raise BadRequestException(
                f"La OT en estado '{work_order.estado}' es de solo lectura."
            )

    def _is_mechanic(self) -> bool:
        return getattr(getattr(self.current_user, "role", None), "code", None) == "TECNICO"

    def _ensure_mechanic_assignment(self, work_order: OrdenTrabajo) -> None:
        if self._is_mechanic() and work_order.mecanico_id != self.current_user.id:
            raise BadRequestException("Debes tomar esta recepción antes de gestionarla.")

    def _recalculate(self, work_order: OrdenTrabajo) -> None:
        if is_ecoser(work_order.cliente):
            work_order.subtotal = 0
            work_order.descuento = 0
            work_order.iva = 0
            work_order.total = 0
            return

        labor_total = sum(float(item.subtotal or 0) for item in work_order.mano_obra)
        parts_total = sum(float(item.total or 0) for item in work_order.repuestos)
        subtotal = round(labor_total + parts_total, 2)
        discount = min(max(float(work_order.descuento or 0), 0), subtotal)
        taxable = round(subtotal - discount, 2)
        tax = round(taxable * self.TAX_RATE, 2)

        work_order.subtotal = subtotal
        work_order.descuento = discount
        work_order.iva = tax
        work_order.total = round(taxable + tax, 2)

    def _history(
        self,
        work_order: OrdenTrabajo,
        current_user: Usuario,
        *,
        action: str,
        previous_status: str | None = None,
        new_status: str | None = None,
        comment: str | None = None,
    ) -> None:
        self.repository.add_history(
            HistorialOT(
                orden_id=work_order.id,
                usuario_id=current_user.id,
                accion=action,
                estado_anterior=previous_status,
                estado_nuevo=new_status,
                comentario=comment,
            )
        )

    @staticmethod
    def _mechanic_comment(
        previous_mechanic: Usuario | None,
        mechanic: Usuario | None,
    ) -> str:
        if mechanic is None:
            previous_name = (
                previous_mechanic.nombre
                if previous_mechanic is not None
                else "sin asignación previa"
            )
            return f"Se removió la asignación de {previous_name}."

        if previous_mechanic is None:
            return f"OT asignada a {mechanic.nombre}."

        return (
            f"Mecánico reasignado de "
            f"{previous_mechanic.nombre} a {mechanic.nombre}."
        )
