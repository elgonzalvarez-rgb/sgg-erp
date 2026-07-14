from datetime import datetime

from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestException, NotFoundException
from app.models.historial_ot import HistorialOT
from app.models.mano_obra_ot import ManoObraOT
from app.models.orden_trabajo import OrdenTrabajo
from app.models.repuesto_ot import RepuestoOT
from app.models.usuario import Usuario
from app.modules.work_orders.constants import ALLOWED_TRANSITIONS, WorkOrderStatus
from app.modules.work_orders.repository import WorkOrderRepository
from app.modules.work_orders.schemas import (
    DiscountUpdate,
    LaborCreate,
    PartCreate,
    WorkOrderAssignMechanic,
    WorkOrderChangeStatus,
    WorkOrderDiagnosisUpdate,
)


class WorkOrderService:
    TAX_RATE = 0.19

    def __init__(self, db: Session):
        self.db = db
        self.repository = WorkOrderRepository(db)

    def list(self, **filters):
        return self.repository.list(**filters)

    def get(self, work_order_id: int) -> OrdenTrabajo:
        work_order = self.repository.get(work_order_id)
        if work_order is None:
            raise NotFoundException("Orden de trabajo", work_order_id)
        return work_order

    def list_mechanics(self):
        return self.repository.list_mechanics()

    def assign_mechanic(self, work_order_id: int, data: WorkOrderAssignMechanic, current_user: Usuario) -> OrdenTrabajo:
        work_order = self.get(work_order_id)
        previous = work_order.mecanico_id
        mechanic = None
        if data.mecanico_id is not None:
            mechanic = self.repository.get_user(data.mecanico_id)
            if mechanic is None or not mechanic.activo:
                raise BadRequestException("El mecánico seleccionado no está disponible.")
        work_order.mecanico_id = mechanic.id if mechanic else None
        self._history(work_order, current_user, action="ASIGNACION_MECANICO", comment=data.comentario or self._mechanic_comment(previous, mechanic))
        self.db.commit()
        return self.repository.refresh(work_order)

    def change_status(self, work_order_id: int, data: WorkOrderChangeStatus, current_user: Usuario) -> OrdenTrabajo:
        work_order = self.get(work_order_id)
        previous = work_order.estado
        new_status = data.estado.value
        if previous == new_status:
            return work_order
        allowed = ALLOWED_TRANSITIONS.get(previous, set())
        if new_status not in allowed:
            raise BadRequestException(
                f"No se permite cambiar la OT desde '{previous}' a '{new_status}'.",
                details={"allowed_statuses": sorted(allowed)},
            )
        if new_status == WorkOrderStatus.QUOTATION.value and not (work_order.diagnostico or "").strip():
            raise BadRequestException("Debes registrar un diagnóstico antes de pasar a Cotización.")
        work_order.estado = new_status
        if new_status == WorkOrderStatus.DELIVERED.value:
            work_order.fecha_salida = datetime.utcnow()
        elif previous == WorkOrderStatus.DELIVERED.value:
            work_order.fecha_salida = None
        self._history(work_order, current_user, action="CAMBIO_ESTADO", previous_status=previous, new_status=new_status, comment=data.comentario)
        self.db.commit()
        return self.repository.refresh(work_order)

    def update_diagnosis(self, work_order_id: int, data: WorkOrderDiagnosisUpdate, current_user: Usuario) -> OrdenTrabajo:
        work_order = self.get(work_order_id)
        work_order.diagnostico = data.diagnostico.strip()
        if data.observaciones is not None:
            work_order.observaciones = data.observaciones.strip() or None
        self._history(work_order, current_user, action="DIAGNOSTICO_ACTUALIZADO", comment="Diagnóstico técnico actualizado.")
        self.db.commit()
        return self.repository.refresh(work_order)

    def add_labor(self, work_order_id: int, data: LaborCreate, current_user: Usuario) -> OrdenTrabajo:
        work_order = self.get(work_order_id)
        mechanic = self.repository.get_user(data.mecanico_id)
        if mechanic is None or not mechanic.activo:
            raise BadRequestException("El mecánico seleccionado no está disponible.")
        subtotal = round(data.horas * data.valor_hora, 2)
        self.repository.add_labor(
            ManoObraOT(
                orden_id=work_order.id,
                mecanico_id=mechanic.id,
                descripcion=data.descripcion,
                horas=data.horas,
                valor_hora=data.valor_hora,
                subtotal=subtotal,
            )
        )
        self._history(work_order, current_user, action="MANO_OBRA_AGREGADA", comment=f"{data.descripcion}: {data.horas} h.")
        self.db.flush()
        self._recalculate(work_order)
        self.db.commit()
        return self.repository.refresh(work_order)

    def delete_labor(self, work_order_id: int, item_id: int, current_user: Usuario) -> OrdenTrabajo:
        work_order = self.get(work_order_id)
        item = self.repository.get_labor(item_id)
        if item is None or item.orden_id != work_order.id:
            raise NotFoundException("Mano de obra", item_id)
        description = item.descripcion
        self.repository.delete(item)
        self.db.flush()
        self._history(work_order, current_user, action="MANO_OBRA_ELIMINADA", comment=description)
        self._recalculate(work_order)
        self.db.commit()
        return self.repository.refresh(work_order)

    def add_part(self, work_order_id: int, data: PartCreate, current_user: Usuario) -> OrdenTrabajo:
        work_order = self.get(work_order_id)
        total = round(data.cantidad * data.precio, 2)
        self.repository.add_part(
            RepuestoOT(
                orden_id=work_order.id,
                descripcion=data.descripcion,
                cantidad=data.cantidad,
                precio=data.precio,
                total=total,
            )
        )
        self._history(work_order, current_user, action="REPUESTO_AGREGADO", comment=f"{data.descripcion}: {data.cantidad} unidad(es).")
        self.db.flush()
        self._recalculate(work_order)
        self.db.commit()
        return self.repository.refresh(work_order)

    def delete_part(self, work_order_id: int, item_id: int, current_user: Usuario) -> OrdenTrabajo:
        work_order = self.get(work_order_id)
        item = self.repository.get_part(item_id)
        if item is None or item.orden_id != work_order.id:
            raise NotFoundException("Repuesto", item_id)
        description = item.descripcion or "Repuesto"
        self.repository.delete(item)
        self.db.flush()
        self._history(work_order, current_user, action="REPUESTO_ELIMINADO", comment=description)
        self._recalculate(work_order)
        self.db.commit()
        return self.repository.refresh(work_order)

    def update_discount(self, work_order_id: int, data: DiscountUpdate, current_user: Usuario) -> OrdenTrabajo:
        work_order = self.get(work_order_id)
        work_order.descuento = round(data.descuento, 2)
        self._recalculate(work_order)
        self._history(work_order, current_user, action="DESCUENTO_ACTUALIZADO", comment=f"Descuento: {work_order.descuento:.2f}")
        self.db.commit()
        return self.repository.refresh(work_order)

    def _recalculate(self, work_order: OrdenTrabajo) -> None:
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

    def _history(self, work_order: OrdenTrabajo, current_user: Usuario, *, action: str, previous_status: str | None = None, new_status: str | None = None, comment: str | None = None) -> None:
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
    def _mechanic_comment(previous: int | None, mechanic: Usuario | None) -> str:
        if mechanic is None:
            return "Se removió la asignación de mecánico."
        if previous is None:
            return f"OT asignada a {mechanic.nombre}."
        return f"Mecánico reasignado a {mechanic.nombre}."
