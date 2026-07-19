from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestException, ConflictException, NotFoundException
from app.models.movimiento_inventario import MovimientoInventario
from app.models.repuesto import Repuesto
from app.models.usuario import Usuario
from app.schemas.repuesto import MovimientoCreate, RepuestoCreate, RepuestoUpdate


class RepuestoService:
    def __init__(self, db: Session):
        self.db = db

    def listar(self, query: str | None = None, solo_criticos: bool = False):
        stmt = select(Repuesto).where(Repuesto.activo.is_(True))
        if query:
            pattern = f"%{query.strip()}%"
            stmt = stmt.where(or_(Repuesto.codigo.ilike(pattern), Repuesto.nombre.ilike(pattern), Repuesto.descripcion.ilike(pattern)))
        if solo_criticos:
            stmt = stmt.where(Repuesto.stock <= Repuesto.stock_minimo)
        items = list(self.db.scalars(stmt.order_by(Repuesto.nombre)).all())
        for item in items:
            item.stock_critico = float(item.stock or 0) <= float(item.stock_minimo or 0)
        return items

    def obtener(self, repuesto_id: int):
        item = self.db.get(Repuesto, repuesto_id)
        if item is None:
            raise NotFoundException("Repuesto", repuesto_id)
        item.stock_critico = float(item.stock or 0) <= float(item.stock_minimo or 0)
        return item

    def crear(self, data: RepuestoCreate, current_user: Usuario | None = None):
        if self.db.scalar(select(Repuesto).where(Repuesto.codigo == data.codigo.strip())):
            raise ConflictException("Ya existe un repuesto con ese código.")
        item = Repuesto(**data.model_dump())
        self.db.add(item)
        self.db.flush()
        if item.stock > 0:
            self._movement(item, "ENTRADA", item.stock, current_user, "Stock inicial", None, item.precio)
        self.db.commit()
        return self.obtener(item.id)

    def actualizar(self, repuesto_id: int, data: RepuestoUpdate):
        item = self.obtener(repuesto_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(item, field, value)
        self.db.commit()
        return self.obtener(item.id)

    def eliminar(self, repuesto_id: int):
        item = self.obtener(repuesto_id)
        item.activo = False
        self.db.commit()
        return {"success": True}

    def mover(self, repuesto_id: int, data: MovimientoCreate, current_user: Usuario | None = None):
        item = self.obtener(repuesto_id)
        amount = float(data.cantidad)
        if data.tipo in {"ENTRADA", "SALIDA"} and amount <= 0:
            raise BadRequestException("La cantidad debe ser mayor que cero.")
        if data.tipo == "AJUSTE" and amount < 0:
            raise BadRequestException("El stock ajustado no puede ser negativo.")
        previous = float(item.stock or 0)
        if data.tipo == "ENTRADA":
            new_stock = previous + amount
        elif data.tipo == "SALIDA":
            if amount > previous:
                raise ConflictException("Stock insuficiente para realizar la salida.")
            new_stock = previous - amount
        else:
            new_stock = amount
        item.stock = new_stock
        self._movement(item, data.tipo, amount, current_user, data.motivo, data.referencia, data.costo_unitario or item.precio, previous=previous)
        self.db.commit()
        return self.obtener(item.id)

    def kardex(self, repuesto_id: int, limit: int = 100):
        self.obtener(repuesto_id)
        stmt = select(MovimientoInventario).where(MovimientoInventario.repuesto_id == repuesto_id).order_by(MovimientoInventario.created_at.desc(), MovimientoInventario.id.desc()).limit(limit)
        return list(self.db.scalars(stmt).all())

    def resumen(self):
        items = self.listar()
        return {
            "total_productos": len(items),
            "productos_criticos": sum(1 for item in items if item.stock_critico),
            "productos_sin_stock": sum(1 for item in items if float(item.stock or 0) <= 0),
            "valorizacion": round(sum(float(item.stock or 0) * float(item.precio or 0) for item in items), 2),
        }

    def consume_for_order(self, repuesto_id: int, cantidad: float, orden_id: int, current_user: Usuario):
        item = self.obtener(repuesto_id)
        previous = float(item.stock or 0)
        if cantidad > previous:
            raise ConflictException(f"Stock insuficiente para {item.nombre}. Disponible: {previous:g}.")
        item.stock = previous - cantidad
        self._movement(item, "SALIDA", cantidad, current_user, f"Consumo OT #{orden_id}", f"OT-{orden_id}", item.precio, orden_id=orden_id, previous=previous)
        return item

    def reverse_order_consumption(self, repuesto_id: int, cantidad: float, orden_id: int, current_user: Usuario):
        item = self.obtener(repuesto_id)
        previous = float(item.stock or 0)
        item.stock = previous + cantidad
        self._movement(item, "ENTRADA", cantidad, current_user, f"Reversa consumo OT #{orden_id}", f"REV-OT-{orden_id}", item.precio, orden_id=orden_id, previous=previous)
        return item

    def _movement(self, item, movement_type, amount, user, reason, reference, cost, orden_id=None, previous=None):
        before = float(item.stock or 0) if previous is None else float(previous)
        self.db.add(MovimientoInventario(repuesto_id=item.id, orden_id=orden_id, usuario_id=getattr(user, "id", None), tipo=movement_type, cantidad=float(amount), stock_anterior=before, stock_nuevo=float(item.stock or 0), costo_unitario=float(cost or 0), motivo=reason, referencia=reference))
