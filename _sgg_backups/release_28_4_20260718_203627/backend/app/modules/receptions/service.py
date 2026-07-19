import logging
from datetime import datetime, timezone

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import (
    BadRequestException,
    ConflictException,
    NotFoundException,
)
from app.models.orden_trabajo import OrdenTrabajo
from app.models.ejecucion_ot import EjecucionOT
from app.models.usuario import Usuario
from app.modules.receptions.constants import ReceptionStatus
from app.modules.receptions.models import (
    Reception,
    ReceptionAccessory,
    ReceptionChecklistItem,
)
from app.modules.receptions.repository import ReceptionRepository
from app.modules.receptions.schemas import (
    ReceptionCancel,
    ReceptionCreate,
)


logger = logging.getLogger("sgg")


class ReceptionService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = ReceptionRepository(db)

    def list(self, **filters):
        return self.repository.list(**filters)

    def get(self, reception_id: int) -> Reception:
        reception = self.repository.get(reception_id)

        if reception is None:
            raise NotFoundException(
                "Recepción",
                reception_id,
            )

        return reception

    def create(
        self,
        data: ReceptionCreate,
        current_user: Usuario,
    ) -> Reception:
        role_code = getattr(getattr(current_user, "role", None), "code", None)
        if role_code == "TECNICO":
            active_execution = self.db.query(EjecucionOT).filter(
                EjecucionOT.mecanico_id == current_user.id,
                EjecucionOT.estado.in_(["EN_CURSO", "PAUSADA"]),
            ).first()
            if active_execution is not None:
                raise ConflictException(
                    "Ya tienes una intervención activa. Finalízala antes de iniciar otro equipo."
                )
        client = self.repository.get_client(
            data.cliente_id,
        )

        if client is None:
            raise NotFoundException(
                "Cliente",
                data.cliente_id,
            )

        vehicle = self.repository.get_vehicle(
            data.vehiculo_id,
        )

        if vehicle is None:
            raise NotFoundException(
                "Vehículo",
                data.vehiculo_id,
            )

        if vehicle.cliente_id != client.id:
            raise BadRequestException(
                "El vehículo seleccionado no pertenece "
                "al cliente informado."
            )

        is_hydraulic = vehicle.tipo_vehiculo == "CENTRAL_HIDRAULICA"
        lectura_actual = vehicle.kilometraje or 0
        lectura_ingresada = None if is_hydraulic else data.kilometraje

        if (
            lectura_ingresada is not None
            and lectura_ingresada < lectura_actual
        ):
            raise BadRequestException(
                ("El horómetro" if is_hydraulic else "El kilometraje")
                + " de recepción no puede ser inferior a la lectura actual.",
                details={
                    "lectura_actual": lectura_actual,
                },
            )

        if (
            self.repository.count_active_for_vehicle(
                vehicle.id,
            )
            > 0
        ):
            raise ConflictException(
                "El vehículo ya tiene una recepción activa "
                "sin OT generada."
            )

        reception = Reception(
            numero=self.repository.next_reception_number(),
            cliente_id=client.id,
            vehiculo_id=vehicle.id,
            recepcionista_id=current_user.id,
            estado=ReceptionStatus.RECEIVED.value,
            prioridad=data.prioridad.value,
            motivo_ingreso=data.motivo_ingreso.strip(),
            kilometraje=data.kilometraje,
            horometro=data.horometro,
            nivel_combustible=data.nivel_combustible,
            observaciones=(
                data.observaciones.strip()
                if data.observaciones
                else None
            ),
            danos_visibles=(
                data.danos_visibles.strip()
                if data.danos_visibles
                else None
            ),
        )

        reception.checklist = [
            ReceptionChecklistItem(
                codigo=item.codigo.strip().upper(),
                nombre=item.nombre.strip(),
                estado=item.estado.value,
                comentario=(
                    item.comentario.strip()
                    if item.comentario
                    else None
                ),
            )
            for item in data.checklist
        ]

        reception.accesorios = [
            ReceptionAccessory(
                nombre=item.nombre.strip(),
                entregado=item.entregado,
                observacion=(
                    item.observacion.strip()
                    if item.observacion
                    else None
                ),
            )
            for item in data.accesorios
        ]

        try:
            self.repository.add(reception)

            # Fuerza la inserción preliminar para obtener
            # el ID de la recepción dentro de la transacción.
            self.db.flush()

            if lectura_ingresada is not None and lectura_ingresada > lectura_actual:
                # La columna historica kilometraje conserva la lectura operacional
                # principal: kilometraje para vehiculos y horometro para centrales.
                vehicle.kilometraje = lectura_ingresada

            if is_hydraulic:
                vehicle.fecha_ultima_visita = datetime.now(timezone.utc).date()
                vehicle.proxima_visita = self._add_months(vehicle.fecha_ultima_visita, 6)

            if data.generar_ot:
                work_order = self._generate_work_order(reception)
                if role_code == "TECNICO":
                    work_order.mecanico_id = current_user.id
                    work_order.estado = "En reparación"
                    self.db.add(EjecucionOT(
                        orden_id=work_order.id,
                        mecanico_id=current_user.id,
                        iniciado_por_id=current_user.id,
                        estado="EN_CURSO",
                        iniciado_en=datetime.utcnow(),
                        comentario="Intervención iniciada desde la Recepción inteligente.",
                    ))

            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()

            original_error = getattr(
                exc,
                "orig",
                exc,
            )

            logger.exception(
                "Conflicto de integridad al crear recepción. "
                "cliente_id=%s vehiculo_id=%s detalle=%s",
                data.cliente_id,
                data.vehiculo_id,
                original_error,
            )

            raise ConflictException(
                "No fue posible generar la recepción por "
                "un conflicto de datos."
            ) from exc

        except Exception:
            self.db.rollback()

            logger.exception(
                "Error inesperado al crear recepción. "
                "cliente_id=%s vehiculo_id=%s",
                data.cliente_id,
                data.vehiculo_id,
            )

            raise

        return self.repository.refresh(reception)

    @staticmethod
    def _add_months(value, months):
        import calendar
        month = value.month - 1 + months
        year = value.year + month // 12
        month = month % 12 + 1
        day = min(value.day, calendar.monthrange(year, month)[1])
        return value.replace(year=year, month=month, day=day)

    def generate_work_order(
        self,
        reception_id: int,
    ) -> Reception:
        reception = self.get(reception_id)

        if (
            reception.estado
            == ReceptionStatus.CANCELLED.value
        ):
            raise BadRequestException(
                "No se puede generar una OT desde una "
                "recepción cancelada."
            )

        if reception.orden_trabajo_id is not None:
            raise ConflictException(
                "La recepción ya tiene una orden de "
                "trabajo asociada."
            )

        try:
            self._generate_work_order(reception)
            self.db.commit()

        except IntegrityError as exc:
            self.db.rollback()

            logger.exception(
                "Conflicto de integridad al generar OT "
                "para recepción id=%s. Detalle=%s",
                reception_id,
                getattr(exc, "orig", exc),
            )

            raise ConflictException(
                "No fue posible generar la orden de "
                "trabajo por un conflicto de datos."
            ) from exc

        except Exception:
            self.db.rollback()

            logger.exception(
                "Error inesperado al generar OT para "
                "recepción id=%s",
                reception_id,
            )

            raise

        return self.repository.refresh(reception)

    def cancel(
        self,
        reception_id: int,
        data: ReceptionCancel,
        current_user: Usuario,
    ) -> Reception:
        reception = self.get(reception_id)

        if reception.orden_trabajo_id is not None:
            raise ConflictException(
                "No se puede cancelar una recepción que "
                "ya generó una OT."
            )

        if (
            reception.estado
            == ReceptionStatus.CANCELLED.value
        ):
            return reception

        reception.estado = (
            ReceptionStatus.CANCELLED.value
        )
        reception.active = False
        reception.cancelada_en = datetime.now(
            timezone.utc,
        )
        reception.cancelada_por_id = current_user.id
        reception.motivo_cancelacion = (
            data.motivo.strip()
        )

        try:
            self.db.commit()

        except Exception:
            self.db.rollback()

            logger.exception(
                "Error al cancelar recepción id=%s",
                reception_id,
            )

            raise

        return self.repository.refresh(reception)

    def _generate_work_order(
        self,
        reception: Reception,
    ) -> OrdenTrabajo:
        work_order = OrdenTrabajo(
            numero_ot=(
                self.repository.next_work_order_number()
            ),
            cliente_id=reception.cliente_id,
            vehiculo_id=reception.vehiculo_id,
            kilometraje=reception.kilometraje,
            combustible=reception.nivel_combustible,
            descripcion=reception.motivo_ingreso,
            observaciones=reception.observaciones,
            prioridad=self._work_order_priority(
                reception.prioridad,
            ),
            estado="Recepción",
            subtotal=0,
            iva=0,
            descuento=0,
            total=0,
        )

        self.repository.add_work_order(work_order)

        # Fundamental: ejecuta el INSERT de la OT y obtiene
        # su clave primaria antes de asociarla a recepción.
        self.db.flush()

        if work_order.id is None:
            raise RuntimeError(
                "No fue posible obtener el ID de la "
                "orden de trabajo generada."
            )

        reception.orden_trabajo_id = work_order.id
        reception.estado = (
            ReceptionStatus.WORK_ORDER_GENERATED.value
        )

        # Fuerza la actualización de la recepción dentro
        # de la misma transacción.
        self.db.flush()

        return work_order

    @staticmethod
    def _work_order_priority(
        reception_priority: str | None,
    ) -> str:
        priorities = {
            "NORMAL": "Normal",
            "MEDIA": "Media",
            "ALTA": "Alta",
            "CRITICA": "Crítica",
        }

        normalized = (
            reception_priority or "NORMAL"
        ).strip().upper()

        return priorities.get(
            normalized,
            "Normal",
        )
