from datetime import datetime
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.models.movimiento_inventario import MovimientoInventario
from app.models.orden_trabajo import OrdenTrabajo
from app.models.repuesto import Repuesto
from app.modules.inventory_integration.models import InventoryReservation
from app.modules.purchasing.models import PurchaseRequisition, PurchaseRequisitionItem

ACTIVE = "RESERVED"

class InventoryIntegrationService:
    def __init__(self, db: Session): self.db = db

    def _part(self, part_id: int, lock: bool = False) -> Repuesto:
        stmt = select(Repuesto).where(Repuesto.id == part_id, Repuesto.activo.is_(True))
        if lock: stmt = stmt.with_for_update()
        part = self.db.scalar(stmt)
        if not part: raise HTTPException(status.HTTP_404_NOT_FOUND, "Repuesto no encontrado o inactivo")
        return part

    def _order(self, order_id: int) -> OrdenTrabajo:
        order = self.db.get(OrdenTrabajo, order_id)
        if not order: raise HTTPException(status.HTTP_404_NOT_FOUND, "Orden de trabajo no encontrada")
        return order

    def _reserved(self, part_id: int) -> float:
        return float(self.db.scalar(select(func.coalesce(func.sum(InventoryReservation.quantity), 0)).where(
            InventoryReservation.spare_part_id == part_id,
            InventoryReservation.status == ACTIVE,
        )) or 0)

    def availability(self, part_id: int):
        part = self._part(part_id)
        reserved = self._reserved(part_id)
        available = float(part.stock or 0) - reserved
        minimum = float(part.stock_minimo or 0)
        return {"spare_part_id": part.id, "stock": float(part.stock or 0), "reserved": reserved,
                "available": available, "stock_minimum": minimum, "low_stock": available <= minimum}

    def reserve(self, order_id: int, part_id: int, quantity: float, user_id: int | None):
        self._order(order_id); part = self._part(part_id, lock=True)
        existing = self.db.scalar(select(InventoryReservation).where(
            InventoryReservation.work_order_id == order_id,
            InventoryReservation.spare_part_id == part_id,
            InventoryReservation.status == ACTIVE,
        ).with_for_update())
        current = float(existing.quantity if existing else 0)
        available = float(part.stock or 0) - self._reserved(part_id) + current
        if quantity > available:
            raise HTTPException(status.HTTP_409_CONFLICT, f"Stock disponible insuficiente. Disponible: {available:g}")
        if existing: existing.quantity = quantity
        else:
            existing = InventoryReservation(work_order_id=order_id, spare_part_id=part_id,
                                            quantity=quantity, status=ACTIVE, created_by_id=user_id)
            self.db.add(existing)
        self.db.commit(); self.db.refresh(existing)
        return existing, self.availability(part_id)

    def release(self, reservation_id: int):
        reservation = self.db.scalar(select(InventoryReservation).where(InventoryReservation.id == reservation_id).with_for_update())
        if not reservation: raise HTTPException(status.HTTP_404_NOT_FOUND, "Reserva no encontrada")
        if reservation.status != ACTIVE: raise HTTPException(status.HTTP_409_CONFLICT, "La reserva ya fue procesada")
        reservation.status = "RELEASED"; self.db.commit(); self.db.refresh(reservation)
        return reservation, self.availability(reservation.spare_part_id)

    def consume(self, reservation_id: int, user_id: int | None, expected_order_id: int | None = None, commit: bool = True):
        reservation = self.db.scalar(select(InventoryReservation).where(InventoryReservation.id == reservation_id).with_for_update())
        if not reservation: raise HTTPException(status.HTTP_404_NOT_FOUND, "Reserva no encontrada")
        if reservation.status != ACTIVE: raise HTTPException(status.HTTP_409_CONFLICT, "La reserva ya fue procesada")
        if expected_order_id is not None and reservation.work_order_id != expected_order_id:
            raise HTTPException(status.HTTP_409_CONFLICT, "La reserva no pertenece a esta orden de trabajo")
        part = self._part(reservation.spare_part_id, lock=True)
        previous = float(part.stock or 0); quantity = float(reservation.quantity)
        if previous < quantity: raise HTTPException(status.HTTP_409_CONFLICT, "Stock físico insuficiente para consumir la reserva")
        part.stock = previous - quantity
        reservation.status = "CONSUMED"
        self.db.add(MovimientoInventario(repuesto_id=part.id, orden_id=reservation.work_order_id,
            usuario_id=user_id, tipo="SALIDA", cantidad=quantity, stock_anterior=previous,
            stock_nuevo=float(part.stock), costo_unitario=float(part.costo or 0),
            motivo="Consumo de reserva asociada a OT", referencia=f"RES-{reservation.id}"))
        if commit:
            self.db.commit(); self.db.refresh(reservation)
        else:
            self.db.flush()
        return reservation, self.availability(part.id)

    def mark_returned(self, order_id: int, part_id: int, quantity: float):
        reservation = self.db.scalar(select(InventoryReservation).where(
            InventoryReservation.work_order_id == order_id,
            InventoryReservation.spare_part_id == part_id,
            InventoryReservation.status == "CONSUMED",
            InventoryReservation.quantity == quantity,
        ).order_by(InventoryReservation.updated_at.desc()).with_for_update())
        if reservation:
            reservation.status = "RETURNED"
            self.db.flush()
        return reservation

    def request_shortage(self, order_id: int, part_id: int, quantity: float, priority: str, notes: str | None, user_id: int):
        order = self._order(order_id)
        part = self._part(part_id)
        available = max(self.availability(part_id)["available"], 0)
        needed = max(float(quantity) - available, 0)
        if needed <= 0:
            raise HTTPException(status.HTTP_409_CONFLICT, "Existe stock disponible suficiente; realiza una reserva.")
        duplicate = self.db.scalar(select(PurchaseRequisition).join(PurchaseRequisitionItem).where(
            PurchaseRequisition.work_order_id == order_id,
            PurchaseRequisition.estado.in_(["BORRADOR", "SOLICITADA", "APROBADA"]),
            PurchaseRequisitionItem.repuesto_id == part_id,
        ))
        if duplicate:
            raise HTTPException(status.HTTP_409_CONFLICT, f"La OT ya posee una solicitud de compra activa: {duplicate.numero}")
        last_id = self.db.scalar(select(func.max(PurchaseRequisition.id))) or 0
        request = PurchaseRequisition(
            numero=f"SC-{last_id + 1:06d}", estado="SOLICITADA", prioridad=priority,
            centro_costo=f"OT {order.numero_ot}", motivo=f"Falta de stock para {order.numero_ot}",
            observaciones=(notes or "").strip() or None, solicitado_por_id=user_id,
            solicitada_en=datetime.utcnow(), work_order_id=order_id,
            items=[PurchaseRequisitionItem(repuesto_id=part.id, descripcion=part.nombre,
                cantidad=needed, observaciones=f"Requerido por {order.numero_ot}", urgencia=priority)],
        )
        self.db.add(request); self.db.commit(); self.db.refresh(request)
        return {"id": request.id, "number": request.numero, "status": request.estado,
                "work_order_id": order_id, "spare_part_id": part.id, "quantity": needed,
                "message": "Solicitud de compra creada y vinculada a la OT."}

    def list_order(self, order_id: int):
        self._order(order_id)
        return list(self.db.scalars(select(InventoryReservation).where(
            InventoryReservation.work_order_id == order_id).order_by(InventoryReservation.created_at.desc())))
