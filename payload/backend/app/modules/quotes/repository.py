from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.cotizacion import Cotizacion
from app.models.historial_ot import HistorialOT
from app.models.orden_trabajo import OrdenTrabajo


class QuoteRepository:
    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _options():
        order_loader = selectinload(Cotizacion.orden)

        return (
            order_loader.selectinload(OrdenTrabajo.cliente),
            order_loader.selectinload(OrdenTrabajo.vehiculo),
            order_loader.selectinload(OrdenTrabajo.mecanico),
            selectinload(Cotizacion.created_by),
            selectinload(Cotizacion.items),
        )

    def list(
        self,
        *,
        estado: str | None = None,
        orden_id: int | None = None,
    ):
        stmt = select(Cotizacion).options(*self._options())

        if estado:
            stmt = stmt.where(Cotizacion.estado == estado)

        if orden_id is not None:
            stmt = stmt.where(Cotizacion.orden_id == orden_id)

        stmt = stmt.order_by(
            Cotizacion.created_at.desc(),
            Cotizacion.id.desc(),
        )

        return list(self.db.scalars(stmt).unique().all())

    def get(self, quote_id: int) -> Cotizacion | None:
        stmt = (
            select(Cotizacion)
            .options(*self._options())
            .where(Cotizacion.id == quote_id)
        )
        return self.db.scalar(stmt)

    def get_order(self, order_id: int) -> OrdenTrabajo | None:
        stmt = (
            select(OrdenTrabajo)
            .options(
                selectinload(OrdenTrabajo.cliente),
                selectinload(OrdenTrabajo.vehiculo),
                selectinload(OrdenTrabajo.mecanico),
                selectinload(OrdenTrabajo.mano_obra),
                selectinload(OrdenTrabajo.repuestos),
            )
            .where(OrdenTrabajo.id == order_id)
        )
        return self.db.scalar(stmt)

    def list_history(self, order_id: int):
        stmt = (
            select(HistorialOT)
            .options(selectinload(HistorialOT.usuario))
            .where(
                HistorialOT.orden_id == order_id,
                HistorialOT.accion.like("COTIZACION_%"),
            )
            .order_by(HistorialOT.fecha.desc(), HistorialOT.id.desc())
        )
        return list(self.db.scalars(stmt).all())

    def next_number(self) -> str:
        last_id = self.db.scalar(select(func.max(Cotizacion.id))) or 0
        return f"COT-{last_id + 1:06d}"

    def next_version(self, order_id: int) -> int:
        value = self.db.scalar(
            select(func.max(Cotizacion.version)).where(
                Cotizacion.orden_id == order_id
            )
        )
        return int(value or 0) + 1

    def add(self, entity) -> None:
        self.db.add(entity)

    def delete_items(self, quote: Cotizacion) -> None:
        quote.items.clear()

    def refresh(self, quote: Cotizacion) -> Cotizacion:
        self.db.refresh(quote)
        return self.get(quote.id) or quote
