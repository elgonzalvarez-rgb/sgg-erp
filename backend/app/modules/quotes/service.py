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
from app.modules.quotes.schemas import QuoteCreate, QuoteReject, QuoteUpdate
from app.pdf.cotizacion_pdf import generar_pdf_cotizacion
from app.core.client_policies import is_ecoser


class QuoteService:
    TAX_RATE = 0.19

    def __init__(self, db: Session):
        self.db = db
        self.repository = QuoteRepository(db)

    def list(self, **filters):
        return self.repository.list(**filters)

    def summary(self) -> dict:
        quotes = self.repository.list()
        counters = {status.value: 0 for status in QuoteStatus}
        totals = {status.value: 0.0 for status in QuoteStatus}

        for quote in quotes:
            status = str(quote.estado)
            counters[status] = counters.get(status, 0) + 1
            totals[status] = totals.get(status, 0.0) + float(quote.total or 0)

        sent = counters.get(QuoteStatus.SENT.value, 0)
        approved = counters.get(QuoteStatus.APPROVED.value, 0)
        decided = approved + counters.get(QuoteStatus.REJECTED.value, 0)

        return {
            "cantidad_total": len(quotes),
            "cantidad_borrador": counters.get(QuoteStatus.DRAFT.value, 0),
            "cantidad_enviada": sent,
            "cantidad_aprobada": approved,
            "cantidad_rechazada": counters.get(QuoteStatus.REJECTED.value, 0),
            "monto_total": round(sum(float(q.total or 0) for q in quotes), 2),
            "monto_pendiente": round(totals.get(QuoteStatus.SENT.value, 0.0), 2),
            "monto_aprobado": round(totals.get(QuoteStatus.APPROVED.value, 0.0), 2),
            "conversion": round((approved / decided * 100) if decided else 0, 1),
        }

    def get(self, quote_id: int) -> Cotizacion:
        quote = self.repository.get(quote_id)
        if quote is None:
            raise NotFoundException("Cotización", quote_id)
        return quote

    def history(self, quote_id: int):
        quote = self.get(quote_id)
        return [
            {
                "id": event.id,
                "accion": event.accion,
                "comentario": event.comentario,
                "fecha": event.fecha,
                "usuario": event.usuario.nombre if event.usuario else None,
            }
            for event in self.repository.list_history(quote.orden_id)
        ]

    def create(self, data: QuoteCreate, current_user: Usuario) -> Cotizacion:
        if getattr(getattr(current_user, "role", None), "code", None) == "MECHANIC":
            raise BadRequestException("El rol Mecánico no puede crear ni gestionar cotizaciones.")
        order = self.repository.get_order(data.orden_id)
        if order is None:
            raise NotFoundException("Orden de trabajo", data.orden_id)

        if is_ecoser(order.cliente):
            raise BadRequestException(
                "Ecoser utiliza mantenimiento de activos propios; esta OT técnica no admite cotización ni cobro."
            )

        if not (order.diagnostico or "").strip():
            raise BadRequestException(
                "La OT debe tener diagnóstico antes de crear una cotización."
            )

        quote = Cotizacion(
            numero=self.repository.next_number(),
            orden_id=order.id,
            version=self.repository.next_version(order.id),
            estado=QuoteStatus.DRAFT.value,
            observaciones=(data.observaciones or "").strip() or None,
            created_by_id=current_user.id,
        )

        if data.copiar_desde_ot:
            quote.items = self._items_from_order(order)

        self._recalculate(quote)
        self.repository.add(quote)
        self.db.flush()

        order.estado = "Cotización"
        self._history(
            order.id,
            current_user.id,
            "COTIZACION_CREADA",
            f"{quote.numero} versión {quote.version}.",
        )

        self.db.commit()
        return self.repository.refresh(quote)

    def duplicate(
        self,
        quote_id: int,
        current_user: Usuario,
    ) -> Cotizacion:
        source = self.get(quote_id)

        duplicate = Cotizacion(
            numero=self.repository.next_number(),
            orden_id=source.orden_id,
            version=self.repository.next_version(source.orden_id),
            estado=QuoteStatus.DRAFT.value,
            observaciones=source.observaciones,
            descuento=float(source.descuento or 0),
            created_by_id=current_user.id,
            items=[
                CotizacionItem(
                    tipo=item.tipo,
                    descripcion=item.descripcion,
                    cantidad=float(item.cantidad or 0),
                    precio_unitario=float(item.precio_unitario or 0),
                    descuento=float(item.descuento or 0),
                    total=float(item.total or 0),
                    origen_id=item.origen_id,
                )
                for item in source.items
            ],
        )

        self._recalculate(duplicate)
        self.repository.add(duplicate)
        self.db.flush()

        duplicate.orden.estado = "Cotización"
        self._history(
            duplicate.orden_id,
            current_user.id,
            "COTIZACION_DUPLICADA",
            (
                f"{source.numero} v{source.version} → "
                f"{duplicate.numero} v{duplicate.version}."
            ),
        )

        self.db.commit()
        return self.repository.refresh(duplicate)

    def update(
        self,
        quote_id: int,
        data: QuoteUpdate,
        current_user: Usuario,
    ) -> Cotizacion:
        quote = self.get(quote_id)

        if quote.estado != QuoteStatus.DRAFT.value:
            raise ConflictException(
                "Solo una cotización en borrador puede editarse."
            )

        quote.observaciones = (data.observaciones or "").strip() or None
        quote.descuento = float(data.descuento or 0)
        self.repository.delete_items(quote)

        quote.items = [
            CotizacionItem(
                tipo=item.tipo.value,
                descripcion=item.descripcion,
                cantidad=item.cantidad,
                precio_unitario=item.precio_unitario,
                descuento=item.descuento,
                total=self._item_total(
                    item.cantidad,
                    item.precio_unitario,
                    item.descuento,
                ),
            )
            for item in data.items
        ]

        self._recalculate(quote)
        self._history(
            quote.orden_id,
            current_user.id,
            "COTIZACION_ACTUALIZADA",
            f"{quote.numero}: {len(quote.items)} ítem(s).",
        )

        self.db.commit()
        return self.repository.refresh(quote)

    def send(self, quote_id: int, current_user: Usuario) -> Cotizacion:
        quote = self.get(quote_id)

        if quote.estado != QuoteStatus.DRAFT.value:
            raise ConflictException("Solo un borrador puede enviarse.")

        if not quote.items:
            raise BadRequestException(
                "La cotización debe contener al menos un ítem."
            )

        quote.estado = QuoteStatus.SENT.value
        quote.enviada_en = datetime.utcnow()
        quote.orden.estado = "Esperando aprobación"

        self._history(
            quote.orden_id,
            current_user.id,
            "COTIZACION_ENVIADA",
            quote.numero,
        )

        self.db.commit()
        return self.repository.refresh(quote)

    def approve(self, quote_id: int, current_user: Usuario) -> Cotizacion:
        quote = self.get(quote_id)

        if quote.estado != QuoteStatus.SENT.value:
            raise ConflictException(
                "Solo una cotización enviada puede aprobarse."
            )

        quote.estado = QuoteStatus.APPROVED.value
        quote.aprobada_en = datetime.utcnow()
        quote.orden.estado = "En reparación"
        quote.orden.subtotal = float(quote.subtotal or 0)
        quote.orden.descuento = float(quote.descuento or 0)
        quote.orden.iva = float(quote.iva or 0)
        quote.orden.total = float(quote.total or 0)
        quote.orden.financiera_estado = "PENDIENTE"
        quote.orden.monto_pagado = 0

        self._history(
            quote.orden_id,
            current_user.id,
            "COTIZACION_APROBADA",
            quote.numero,
        )

        self.db.commit()
        return self.repository.refresh(quote)

    def reject(
        self,
        quote_id: int,
        data: QuoteReject,
        current_user: Usuario,
    ) -> Cotizacion:
        quote = self.get(quote_id)

        if quote.estado != QuoteStatus.SENT.value:
            raise ConflictException(
                "Solo una cotización enviada puede rechazarse."
            )

        quote.estado = QuoteStatus.REJECTED.value
        quote.rechazada_en = datetime.utcnow()
        quote.motivo_rechazo = data.motivo
        quote.orden.estado = "Diagnóstico"

        self._history(
            quote.orden_id,
            current_user.id,
            "COTIZACION_RECHAZADA",
            f"{quote.numero}: {data.motivo}",
        )

        self.db.commit()
        return self.repository.refresh(quote)

    def pdf(self, quote_id: int, current_user: Usuario) -> tuple[str, bytes]:
        quote = self.get(quote_id)
        content = generar_pdf_cotizacion(quote)

        self._history(
            quote.orden_id,
            current_user.id,
            "COTIZACION_PDF_GENERADO",
            f"{quote.numero} v{quote.version}.",
        )
        self.db.commit()

        filename = f"{quote.numero}_v{quote.version}.pdf"
        return filename, content

    def _items_from_order(self, order):
        items = []

        for labor in order.mano_obra:
            items.append(
                CotizacionItem(
                    tipo=QuoteItemType.LABOR.value,
                    descripcion=labor.descripcion,
                    cantidad=float(labor.horas or 0),
                    precio_unitario=float(labor.valor_hora or 0),
                    descuento=0,
                    total=float(labor.subtotal or 0),
                    origen_id=labor.id,
                )
            )

        for part in order.repuestos:
            items.append(
                CotizacionItem(
                    tipo=QuoteItemType.PART.value,
                    descripcion=part.descripcion or "Repuesto",
                    cantidad=float(part.cantidad or 0),
                    precio_unitario=float(part.precio or 0),
                    descuento=0,
                    total=float(part.total or 0),
                    origen_id=part.id,
                )
            )

        return items

    def _recalculate(self, quote: Cotizacion) -> None:
        subtotal = sum(float(item.total or 0) for item in quote.items)
        discount = min(max(float(quote.descuento or 0), 0), subtotal)
        taxable = subtotal - discount
        tax = round(taxable * self.TAX_RATE, 2)

        quote.subtotal = round(subtotal, 2)
        quote.descuento = round(discount, 2)
        quote.iva = tax
        quote.total = round(taxable + tax, 2)

    @staticmethod
    def _item_total(quantity: float, price: float, discount: float) -> float:
        gross = float(quantity) * float(price)
        return round(max(gross - float(discount or 0), 0), 2)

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
