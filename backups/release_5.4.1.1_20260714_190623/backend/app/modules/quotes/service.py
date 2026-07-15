from __future__ import annotations

from datetime import datetime

from sqlalchemy.orm import Session

from app.core.exceptions import (
    BadRequestException,
    ConflictException,
    NotFoundException,
)
from app.models.cotizacion import Cotizacion, CotizacionItem
from app.models.historial_ot import HistorialOT
from app.models.usuario import Usuario
from app.modules.quotes.constants import QuoteItemType, QuoteStatus
from app.modules.quotes.repository import QuoteRepository
from app.modules.quotes.schemas import (
    QuoteCreate,
    QuoteReject,
    QuoteUpdate,
)


class QuoteService:
    TAX_RATE = 0.19

    def __init__(self, db: Session):
        self.db = db
        self.repository = QuoteRepository(db)

    def list(self, **filters):
        return self.repository.list(**filters)

    def get(self, quote_id: int) -> Cotizacion:
        quote = self.repository.get(quote_id)

        if quote is None:
            raise NotFoundException(
                "Cotización",
                quote_id,
            )

        return quote

    def create(
        self,
        data: QuoteCreate,
        current_user: Usuario,
    ) -> Cotizacion:
        order = self.repository.get_order(
            data.orden_id,
        )

        if order is None:
            raise NotFoundException(
                "Orden de trabajo",
                data.orden_id,
            )

        if not (order.diagnostico or "").strip():
            raise BadRequestException(
                "La OT debe tener diagnóstico antes de crear una cotización."
            )

        quote = Cotizacion(
            numero=self.repository.next_number(),
            orden_id=order.id,
            version=self.repository.next_version(
                order.id,
            ),
            estado=QuoteStatus.DRAFT.value,
            observaciones=(
                data.observaciones or ""
            ).strip() or None,
            created_by_id=current_user.id,
        )

        if data.copiar_desde_ot:
            quote.items = self._items_from_order(
                order,
            )

        self._recalculate(
            quote,
        )

        self.repository.add(
            quote,
        )

        self.db.flush()

        order.estado = "Cotización"

        self._history(
            order_id=order.id,
            user_id=current_user.id,
            action="COTIZACION_CREADA",
            comment=(
                f"{quote.numero} "
                f"versión {quote.version}."
            ),
        )

        self.db.commit()

        return self.repository.refresh(
            quote,
        )

    def update(
        self,
        quote_id: int,
        data: QuoteUpdate,
        current_user: Usuario,
    ) -> Cotizacion:
        quote = self.get(
            quote_id,
        )

        if quote.estado != QuoteStatus.DRAFT.value:
            raise ConflictException(
                "Solo una cotización en borrador puede editarse."
            )

        quote.observaciones = (
            data.observaciones or ""
        ).strip() or None

        quote.descuento = float(
            data.descuento or 0,
        )

        self.repository.delete_items(
            quote,
        )

        quote.items = [
            CotizacionItem(
                tipo=item.tipo.value,
                descripcion=item.descripcion,
                cantidad=item.cantidad,
                precio_unitario=item.precio_unitario,
                descuento=item.descuento,
                total=self._item_total(
                    quantity=item.cantidad,
                    price=item.precio_unitario,
                    discount=item.descuento,
                ),
            )
            for item in data.items
        ]

        self._recalculate(
            quote,
        )

        self._history(
            order_id=quote.orden_id,
            user_id=current_user.id,
            action="COTIZACION_ACTUALIZADA",
            comment=(
                f"{quote.numero}: "
                f"{len(quote.items)} ítem(s)."
            ),
        )

        self.db.commit()

        return self.repository.refresh(
            quote,
        )

    def send(
        self,
        quote_id: int,
        current_user: Usuario,
    ) -> Cotizacion:
        quote = self.get(
            quote_id,
        )

        if quote.estado != QuoteStatus.DRAFT.value:
            raise ConflictException(
                "Solo un borrador puede enviarse."
            )

        if not quote.items:
            raise BadRequestException(
                "La cotización debe contener al menos un ítem."
            )

        quote.estado = QuoteStatus.SENT.value
        quote.enviada_en = datetime.utcnow()

        quote.orden.estado = "Esperando aprobación"

        self._history(
            order_id=quote.orden_id,
            user_id=current_user.id,
            action="COTIZACION_ENVIADA",
            comment=quote.numero,
        )

        self.db.commit()

        return self.repository.refresh(
            quote,
        )

    def approve(
        self,
        quote_id: int,
        current_user: Usuario,
    ) -> Cotizacion:
        quote = self.get(
            quote_id,
        )

        if quote.estado != QuoteStatus.SENT.value:
            raise ConflictException(
                "Solo una cotización enviada puede aprobarse."
            )

        quote.estado = QuoteStatus.APPROVED.value
        quote.aprobada_en = datetime.utcnow()

        quote.orden.estado = "En reparación"

        self._history(
            order_id=quote.orden_id,
            user_id=current_user.id,
            action="COTIZACION_APROBADA",
            comment=quote.numero,
        )

        self.db.commit()

        return self.repository.refresh(
            quote,
        )

    def reject(
        self,
        quote_id: int,
        data: QuoteReject,
        current_user: Usuario,
    ) -> Cotizacion:
        quote = self.get(
            quote_id,
        )

        if quote.estado != QuoteStatus.SENT.value:
            raise ConflictException(
                "Solo una cotización enviada puede rechazarse."
            )

        quote.estado = QuoteStatus.REJECTED.value
        quote.rechazada_en = datetime.utcnow()
        quote.motivo_rechazo = data.motivo

        quote.orden.estado = "Diagnóstico"

        self._history(
            order_id=quote.orden_id,
            user_id=current_user.id,
            action="COTIZACION_RECHAZADA",
            comment=(
                f"{quote.numero}: "
                f"{data.motivo}"
            ),
        )

        self.db.commit()

        return self.repository.refresh(
            quote,
        )

    def _items_from_order(
        self,
        order,
    ):
        items = []

        for labor in order.mano_obra:
            items.append(
                CotizacionItem(
                    tipo=QuoteItemType.LABOR.value,
                    descripcion=labor.descripcion,
                    cantidad=float(
                        labor.horas or 0,
                    ),
                    precio_unitario=float(
                        labor.valor_hora or 0,
                    ),
                    descuento=0,
                    total=float(
                        labor.subtotal or 0,
                    ),
                    origen_id=labor.id,
                )
            )

        for part in order.repuestos:
            items.append(
                CotizacionItem(
                    tipo=QuoteItemType.PART.value,
                    descripcion=(
                        part.descripcion
                        or "Repuesto"
                    ),
                    cantidad=float(
                        part.cantidad or 0,
                    ),
                    precio_unitario=float(
                        part.precio or 0,
                    ),
                    descuento=0,
                    total=float(
                        part.total or 0,
                    ),
                    origen_id=part.id,
                )
            )

        return items

    def _recalculate(
        self,
        quote: Cotizacion,
    ) -> None:
        subtotal = sum(
            float(item.total or 0)
            for item in quote.items
        )

        discount = min(
            max(
                float(quote.descuento or 0),
                0,
            ),
            subtotal,
        )

        taxable = subtotal - discount

        tax = round(
            taxable * self.TAX_RATE,
            2,
        )

        quote.subtotal = round(
            subtotal,
            2,
        )

        quote.descuento = round(
            discount,
            2,
        )

        quote.iva = tax

        quote.total = round(
            taxable + tax,
            2,
        )

    @staticmethod
    def _item_total(
        quantity: float,
        price: float,
        discount: float,
    ) -> float:
        gross = (
            float(quantity)
            * float(price)
        )

        return round(
            max(
                gross - float(discount or 0),
                0,
            ),
            2,
        )

    def _history(
        self,
        order_id: int,
        user_id: int,
        action: str,
        comment: str,
    ) -> None:
        self.repository.add(
            HistorialOT(
                orden_id=order_id,
                usuario_id=user_id,
                accion=action,
                comentario=comment,
            )
        )