import sqlalchemy as sa
from datetime import datetime
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import ConflictException, NotFoundException
from app.communications.email.purchase_order_mailer import PurchaseOrderMailer
from app.models.movimiento_inventario import MovimientoInventario
from app.models.repuesto import Repuesto
from app.modules.purchasing.models import (
    PurchaseOrder,
    PurchaseOrderItem,
    PurchaseReceipt,
    PurchaseReceiptItem,
    PurchaseOrderEmail,
    PurchaseRequisition,
    PurchaseRequisitionItem,
    Supplier,
    SupplierPart,
)
from app.modules.purchasing.schemas import (
    SupplierCreate,
    SupplierPartCreate,
    SupplierUpdate,
    PurchaseOrderCreate,
    PurchaseOrderUpdate,
    PurchaseReceiptCreate,
    PurchaseOrderEmailSend,
    PurchaseRequisitionCreate,
    PurchaseRequisitionUpdate,
    PurchaseRequisitionConvert,
)


class SupplierService:
    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _normalize_rut(value: str) -> str:
        return value.strip().upper()

    def list(self, query: str | None = None, active_only: bool = False):
        stmt = select(Supplier)

        if query:
            pattern = f"%{query.strip()}%"
            stmt = stmt.where(
                or_(
                    Supplier.rut.ilike(pattern),
                    Supplier.razon_social.ilike(pattern),
                    Supplier.nombre_fantasia.ilike(pattern),
                    Supplier.contacto.ilike(pattern),
                )
            )

        if active_only:
            stmt = stmt.where(Supplier.activo.is_(True))

        stmt = stmt.order_by(
            Supplier.activo.desc(),
            Supplier.razon_social.asc(),
        )
        return list(self.db.scalars(stmt).all())

    def get(self, supplier_id: int) -> Supplier:
        supplier = self.db.get(Supplier, supplier_id)
        if supplier is None:
            raise NotFoundException("Proveedor", supplier_id)
        return supplier

    def create(self, data: SupplierCreate) -> Supplier:
        rut = self._normalize_rut(data.rut)
        existing = self.db.scalar(
            select(Supplier).where(Supplier.rut == rut)
        )
        if existing is not None:
            raise ConflictException("Ya existe un proveedor con ese RUT.")

        values = data.model_dump()
        values["rut"] = rut
        values["razon_social"] = data.razon_social.strip()
        supplier = Supplier(**values)

        self.db.add(supplier)
        self.db.commit()
        self.db.refresh(supplier)
        return supplier

    def update(
        self,
        supplier_id: int,
        data: SupplierUpdate,
    ) -> Supplier:
        supplier = self.get(supplier_id)
        values = data.model_dump(exclude_unset=True)

        if "rut" in values and values["rut"] is not None:
            rut = self._normalize_rut(values["rut"])
            existing = self.db.scalar(
                select(Supplier).where(
                    Supplier.rut == rut,
                    Supplier.id != supplier_id,
                )
            )
            if existing is not None:
                raise ConflictException(
                    "Ya existe otro proveedor con ese RUT."
                )
            values["rut"] = rut

        for field, value in values.items():
            setattr(supplier, field, value)

        self.db.commit()
        self.db.refresh(supplier)
        return supplier

    def deactivate(self, supplier_id: int):
        supplier = self.get(supplier_id)
        supplier.activo = False
        self.db.commit()
        return {
            "success": True,
            "message": "Proveedor desactivado correctamente.",
        }

    def catalog(self, supplier_id: int):
        self.get(supplier_id)
        stmt = (
            select(SupplierPart)
            .options(selectinload(SupplierPart.repuesto))
            .where(SupplierPart.proveedor_id == supplier_id)
            .order_by(
                SupplierPart.es_preferido.desc(),
                SupplierPart.updated_at.desc(),
            )
        )
        return list(self.db.scalars(stmt).all())

    def upsert_catalog_item(
        self,
        supplier_id: int,
        data: SupplierPartCreate,
    ):
        self.get(supplier_id)

        part = self.db.get(Repuesto, data.repuesto_id)
        if part is None:
            raise NotFoundException("Repuesto", data.repuesto_id)

        item = self.db.scalar(
            select(SupplierPart).where(
                SupplierPart.proveedor_id == supplier_id,
                SupplierPart.repuesto_id == data.repuesto_id,
            )
        )

        if item is None:
            item = SupplierPart(
                proveedor_id=supplier_id,
                repuesto_id=data.repuesto_id,
            )
            self.db.add(item)

        values = data.model_dump()

        if values.get("es_preferido"):
            preferred_items = self.db.scalars(
                select(SupplierPart).where(
                    SupplierPart.repuesto_id == data.repuesto_id,
                    SupplierPart.id != (item.id or 0),
                )
            ).all()
            for preferred in preferred_items:
                preferred.es_preferido = False

        for field, value in values.items():
            if field != "repuesto_id":
                setattr(item, field, value)

        self.db.commit()

        stmt = (
            select(SupplierPart)
            .options(selectinload(SupplierPart.repuesto))
            .where(SupplierPart.id == item.id)
        )
        return self.db.scalar(stmt)

    def remove_catalog_item(
        self,
        supplier_id: int,
        item_id: int,
    ):
        item = self.db.scalar(
            select(SupplierPart).where(
                SupplierPart.id == item_id,
                SupplierPart.proveedor_id == supplier_id,
            )
        )
        if item is None:
            raise NotFoundException("Ítem de catálogo", item_id)

        self.db.delete(item)
        self.db.commit()
        return {
            "success": True,
            "message": "Repuesto eliminado del catálogo.",
        }


class PurchaseOrderService:
    TAX_RATE = 0.19
    EDITABLE_STATUS = "BORRADOR"

    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _options():
        return (
            selectinload(PurchaseOrder.proveedor),
            selectinload(PurchaseOrder.items).selectinload(
                PurchaseOrderItem.repuesto
            ),
            selectinload(PurchaseOrder.recepciones)
            .selectinload(PurchaseReceipt.items)
            .selectinload(PurchaseReceiptItem.repuesto),
        )

    def list_orders(
        self,
        estado: str | None = None,
        proveedor_id: int | None = None,
    ):
        stmt = select(PurchaseOrder).options(*self._options())

        if estado:
            stmt = stmt.where(PurchaseOrder.estado == estado)

        if proveedor_id:
            stmt = stmt.where(PurchaseOrder.proveedor_id == proveedor_id)

        stmt = stmt.order_by(
            PurchaseOrder.fecha_emision.desc(),
            PurchaseOrder.id.desc(),
        )
        return list(self.db.scalars(stmt).unique().all())

    def get(self, order_id: int) -> PurchaseOrder:
        stmt = (
            select(PurchaseOrder)
            .options(*self._options())
            .where(PurchaseOrder.id == order_id)
        )
        order = self.db.scalar(stmt)
        if order is None:
            raise NotFoundException("Orden de compra", order_id)

        for item in order.items:
            item.cantidad_pendiente = round(
                max(
                    float(item.cantidad or 0)
                    - float(item.cantidad_recibida or 0),
                    0,
                ),
                4,
            )

        return order

    def _next_number(self) -> str:
        last_id = self.db.scalar(select(sa.func.max(PurchaseOrder.id))) or 0
        return f"OC-{last_id + 1:06d}"

    @staticmethod
    def _item_total(item) -> float:
        gross = float(item.cantidad) * float(item.precio_unitario)
        return round(max(gross - float(item.descuento or 0), 0), 2)

    def _recalculate(self, order: PurchaseOrder) -> None:
        subtotal = sum(float(item.total or 0) for item in order.items)
        discount = min(max(float(order.descuento or 0), 0), subtotal)
        taxable = subtotal - discount
        tax = round(taxable * self.TAX_RATE, 2)

        order.subtotal = round(subtotal, 2)
        order.descuento = round(discount, 2)
        order.iva = tax
        order.total = round(taxable + tax, 2)

    def _build_items(self, values):
        items = []
        for item in values:
            part = self.db.get(Repuesto, item.repuesto_id)
            if part is None:
                raise NotFoundException("Repuesto", item.repuesto_id)

            items.append(
                PurchaseOrderItem(
                    repuesto_id=item.repuesto_id,
                    descripcion=item.descripcion.strip(),
                    cantidad=float(item.cantidad),
                    precio_unitario=float(item.precio_unitario),
                    descuento=float(item.descuento or 0),
                    total=self._item_total(item),
                )
            )
        return items

    def create(self, data: PurchaseOrderCreate, current_user) -> PurchaseOrder:
        supplier = self.db.get(Supplier, data.proveedor_id)
        if supplier is None:
            raise NotFoundException("Proveedor", data.proveedor_id)

        order = PurchaseOrder(
            numero=self._next_number(),
            proveedor_id=data.proveedor_id,
            estado="BORRADOR",
            fecha_entrega_estimada=data.fecha_entrega_estimada,
            observaciones=(data.observaciones or "").strip() or None,
            descuento=float(data.descuento or 0),
            created_by_id=current_user.id,
            items=self._build_items(data.items),
        )
        self._recalculate(order)
        self.db.add(order)
        self.db.commit()
        return self.get(order.id)

    def update(
        self,
        order_id: int,
        data: PurchaseOrderUpdate,
    ) -> PurchaseOrder:
        order = self.get(order_id)
        if order.estado != self.EDITABLE_STATUS:
            raise ConflictException(
                "Solo una orden en borrador puede modificarse."
            )

        values = data.model_dump(exclude_unset=True)

        if "proveedor_id" in values:
            supplier = self.db.get(Supplier, values["proveedor_id"])
            if supplier is None:
                raise NotFoundException(
                    "Proveedor",
                    values["proveedor_id"],
                )
            order.proveedor_id = values["proveedor_id"]

        if "fecha_entrega_estimada" in values:
            order.fecha_entrega_estimada = values["fecha_entrega_estimada"]

        if "observaciones" in values:
            order.observaciones = (
                (values["observaciones"] or "").strip() or None
            )

        if "descuento" in values:
            order.descuento = float(values["descuento"] or 0)

        if data.items is not None:
            order.items.clear()
            order.items = self._build_items(data.items)

        self._recalculate(order)
        self.db.commit()
        return self.get(order.id)

    def change_status(
        self,
        order_id: int,
        new_status: str,
    ) -> PurchaseOrder:
        order = self.get(order_id)
        transitions = {
            "BORRADOR": {"ENVIADA", "ANULADA"},
            "ENVIADA": {"APROBADA", "ANULADA"},
            "APROBADA": {"ANULADA"},
            "ANULADA": set(),
        }
        allowed = transitions.get(order.estado, set())
        if new_status not in allowed:
            raise ConflictException(
                f"No se puede pasar de {order.estado} a {new_status}."
            )

        if new_status == "ENVIADA" and not order.items:
            raise ConflictException(
                "La orden debe contener al menos un ítem."
            )

        order.estado = new_status
        self.db.commit()
        return self.get(order.id)

    def _next_receipt_number(self) -> str:
        last_id = self.db.scalar(
            select(sa.func.max(PurchaseReceipt.id))
        ) or 0
        return f"RC-{last_id + 1:06d}"

    def list_receipts(
        self,
        order_id: int,
    ):
        self.get(order_id)

        stmt = (
            select(PurchaseReceipt)
            .options(
                selectinload(PurchaseReceipt.items)
                .selectinload(PurchaseReceiptItem.repuesto)
            )
            .where(
                PurchaseReceipt.orden_compra_id == order_id
            )
            .order_by(
                PurchaseReceipt.fecha_recepcion.desc(),
                PurchaseReceipt.id.desc(),
            )
        )
        return list(
            self.db.scalars(stmt).unique().all()
        )

    def get_receipt(
        self,
        order_id: int,
        receipt_id: int,
    ):
        self.get(order_id)

        stmt = (
            select(PurchaseReceipt)
            .options(
                selectinload(
                    PurchaseReceipt.items
                ).selectinload(
                    PurchaseReceiptItem.repuesto
                )
            )
            .where(
                PurchaseReceipt.id == receipt_id,
                PurchaseReceipt.orden_compra_id
                == order_id,
            )
        )
        receipt = self.db.scalar(stmt)

        if receipt is None:
            raise NotFoundException(
                "Recepción de compra",
                receipt_id,
            )

        return receipt

    def receive(
        self,
        order_id: int,
        data: PurchaseReceiptCreate,
        current_user,
    ):
        order = self.get(order_id)

        if order.estado not in {
            "APROBADA",
            "RECIBIDA_PARCIAL",
        }:
            raise ConflictException(
                "Solo una orden aprobada o parcialmente "
                "recibida puede recepcionarse."
            )

        order_items = {
            item.id: item
            for item in order.items
        }

        receipt = PurchaseReceipt(
            numero=self._next_receipt_number(),
            orden_compra_id=order.id,
            documento_referencia=(
                data.documento_referencia or ""
            ).strip() or None,
            observaciones=(
                data.observaciones or ""
            ).strip() or None,
            recibido_por_id=current_user.id,
        )

        touched_ids: set[int] = set()

        for incoming in data.items:
            if incoming.orden_item_id in touched_ids:
                raise ConflictException(
                    "Un ítem de la OC no puede repetirse "
                    "en la misma recepción."
                )
            touched_ids.add(incoming.orden_item_id)

            order_item = order_items.get(
                incoming.orden_item_id
            )

            if order_item is None:
                raise NotFoundException(
                    "Ítem de orden de compra",
                    incoming.orden_item_id,
                )

            pending = (
                float(order_item.cantidad or 0)
                - float(order_item.cantidad_recibida or 0)
            )
            quantity = float(incoming.cantidad)

            if quantity > pending + 0.000001:
                raise ConflictException(
                    f"El ítem {order_item.descripcion} "
                    f"tiene solo {pending:g} unidad(es) "
                    "pendiente(s)."
                )

            part = self.db.get(
                Repuesto,
                order_item.repuesto_id,
            )
            if part is None:
                raise NotFoundException(
                    "Repuesto",
                    order_item.repuesto_id,
                )

            old_stock = float(part.stock or 0)
            new_stock = old_stock + quantity
            unit_cost = float(
                order_item.precio_unitario or 0
            )

            old_cost = float(part.costo or 0)
            if new_stock > 0:
                weighted_cost = (
                    old_stock * old_cost
                    + quantity * unit_cost
                ) / new_stock
            else:
                weighted_cost = unit_cost

            part.stock = round(new_stock, 4)
            part.costo = round(weighted_cost, 2)
            order_item.cantidad_recibida = round(
                float(order_item.cantidad_recibida or 0)
                + quantity,
                4,
            )

            receipt.items.append(
                PurchaseReceiptItem(
                    orden_item_id=order_item.id,
                    repuesto_id=part.id,
                    cantidad=quantity,
                    costo_unitario=unit_cost,
                    stock_anterior=old_stock,
                    stock_nuevo=new_stock,
                )
            )

            self.db.add(
                MovimientoInventario(
                    repuesto_id=part.id,
                    usuario_id=current_user.id,
                    tipo="ENTRADA",
                    cantidad=quantity,
                    stock_anterior=old_stock,
                    stock_nuevo=new_stock,
                    costo_unitario=unit_cost,
                    motivo="Recepción de orden de compra",
                    referencia=(
                        f"{order.numero} / {receipt.numero}"
                    ),
                )
            )

        self.db.add(receipt)
        self.db.flush()

        all_received = all(
            float(item.cantidad_recibida or 0)
            >= float(item.cantidad or 0) - 0.000001
            for item in order.items
        )
        order.estado = (
            "RECIBIDA_TOTAL"
            if all_received
            else "RECIBIDA_PARCIAL"
        )

        self.db.commit()

        stmt = (
            select(PurchaseReceipt)
            .options(
                selectinload(PurchaseReceipt.items)
                .selectinload(PurchaseReceiptItem.repuesto)
            )
            .where(PurchaseReceipt.id == receipt.id)
        )
        return self.db.scalar(stmt)


def email_history(self, order_id: int):
    self.get(order_id)

    stmt = (
        select(PurchaseOrderEmail)
        .where(
            PurchaseOrderEmail.orden_compra_id
            == order_id
        )
        .order_by(
            PurchaseOrderEmail.enviado_en.desc(),
            PurchaseOrderEmail.id.desc(),
        )
    )
    return list(self.db.scalars(stmt).all())

def send_email(
    self,
    order_id: int,
    data: PurchaseOrderEmailSend,
    current_user,
):
    from app.pdf.orden_compra_pdf import (
        build_purchase_order_pdf,
    )

    order = self.get(order_id)

    if order.estado == "ANULADA":
        raise ConflictException(
            "No se puede enviar una orden anulada."
        )

    subject = (
        (data.asunto or "").strip()
        or f"Orden de compra {order.numero}"
    )
    message_text = (
        (data.mensaje or "").strip()
        or (
            "Estimado proveedor, adjuntamos la orden "
            f"de compra {order.numero}."
        )
    )

    html = (
        "<div style='font-family:Arial,sans-serif'>"
        f"<p>{message_text}</p>"
        f"<p><strong>Proveedor:</strong> "
        f"{order.proveedor.razon_social}</p>"
        f"<p><strong>Total:</strong> "
        f"${float(order.total or 0):,.0f}</p>"
        "<p>Saludos cordiales,<br>SGG ERP</p>"
        "</div>"
    )

    record = PurchaseOrderEmail(
        orden_compra_id=order.id,
        destinatario=str(data.destinatario),
        copia=", ".join(
            str(item)
            for item in data.copia
        ) or None,
        asunto=subject,
        mensaje=message_text,
        estado="PENDIENTE",
        enviado_por_id=current_user.id,
    )
    self.db.add(record)
    self.db.flush()

    try:
        pdf_content = build_purchase_order_pdf(order)
        status = PurchaseOrderMailer().send(
            to=str(data.destinatario),
            cc=[
                str(item)
                for item in data.copia
            ],
            subject=subject,
            html=html,
            pdf_content=pdf_content,
            pdf_filename=f"{order.numero}.pdf",
        )
        record.estado = status
        record.error = None

        if order.estado == "BORRADOR":
            order.estado = "ENVIADA"

        self.db.commit()
    except Exception as error:
        record.estado = "ERROR"
        record.error = str(error)[:4000]
        self.db.commit()
        raise ConflictException(
            "No fue posible enviar el correo: "
            f"{error}"
        ) from error

    self.db.refresh(record)
    return record


class PurchasingDashboardService:
    ACTIVE_PURCHASE_STATUSES = {
        "APROBADA",
        "RECIBIDA_PARCIAL",
        "RECIBIDA_TOTAL",
    }

    def __init__(self, db: Session):
        self.db = db

    def _count_orders(self, status: str) -> int:
        value = self.db.scalar(
            select(sa.func.count(PurchaseOrder.id)).where(
                PurchaseOrder.estado == status
            )
        )
        return int(value or 0)

    def replenishment_suggestions(
        self,
        *,
        limit: int = 100,
    ):
        preferred_subquery = (
            select(
                SupplierPart.repuesto_id.label("repuesto_id"),
                SupplierPart.proveedor_id.label("proveedor_id"),
                SupplierPart.precio_ultimo.label("precio_ultimo"),
                SupplierPart.plazo_entrega_dias.label(
                    "plazo_entrega_dias"
                ),
                sa.func.row_number()
                .over(
                    partition_by=SupplierPart.repuesto_id,
                    order_by=(
                        SupplierPart.es_preferido.desc(),
                        SupplierPart.precio_ultimo.asc(),
                        SupplierPart.updated_at.desc(),
                    ),
                )
                .label("position"),
            )
            .subquery()
        )

        stmt = (
            select(
                Repuesto,
                Supplier,
                preferred_subquery.c.precio_ultimo,
                preferred_subquery.c.plazo_entrega_dias,
            )
            .outerjoin(
                preferred_subquery,
                sa.and_(
                    preferred_subquery.c.repuesto_id == Repuesto.id,
                    preferred_subquery.c.position == 1,
                ),
            )
            .outerjoin(
                Supplier,
                Supplier.id == preferred_subquery.c.proveedor_id,
            )
            .where(
                Repuesto.activo.is_(True),
                Repuesto.stock_minimo.is_not(None),
                Repuesto.stock <= Repuesto.stock_minimo,
            )
            .order_by(
                Repuesto.stock.asc(),
                Repuesto.nombre.asc(),
            )
            .limit(limit)
        )

        rows = self.db.execute(stmt).all()
        result = []

        for part, supplier, reference_price, lead_days in rows:
            current = float(part.stock or 0)
            minimum = float(part.stock_minimo or 0)
            maximum = (
                float(part.stock_maximo)
                if part.stock_maximo is not None
                else None
            )
            target = maximum if maximum is not None else minimum * 2
            suggested = max(target - current, 0)

            result.append(
                {
                    "repuesto_id": part.id,
                    "codigo": part.codigo,
                    "nombre": part.nombre,
                    "marca": part.marca,
                    "stock_actual": current,
                    "stock_minimo": minimum,
                    "stock_maximo": maximum,
                    "cantidad_sugerida": round(suggested, 4),
                    "proveedor_preferido_id": (
                        supplier.id if supplier else None
                    ),
                    "proveedor_preferido": (
                        supplier.razon_social if supplier else None
                    ),
                    "precio_referencia": (
                        float(reference_price)
                        if reference_price is not None
                        else None
                    ),
                    "plazo_entrega_dias": (
                        int(lead_days)
                        if lead_days is not None
                        else None
                    ),
                }
            )

        return result

    def dashboard(self):
        now = datetime.utcnow()
        month_start = datetime(now.year, now.month, 1)

        purchase_total = self.db.scalar(
            select(
                sa.func.coalesce(
                    sa.func.sum(PurchaseOrder.total),
                    0,
                )
            ).where(
                PurchaseOrder.fecha_emision >= month_start,
                PurchaseOrder.estado.in_(
                    self.ACTIVE_PURCHASE_STATUSES
                ),
            )
        )

        active_suppliers = self.db.scalar(
            select(sa.func.count(Supplier.id)).where(
                Supplier.activo.is_(True)
            )
        )

        critical_stock = self.db.scalar(
            select(sa.func.count(Repuesto.id)).where(
                Repuesto.activo.is_(True),
                Repuesto.stock_minimo.is_not(None),
                Repuesto.stock <= Repuesto.stock_minimo,
            )
        )

        no_stock = self.db.scalar(
            select(sa.func.count(Repuesto.id)).where(
                Repuesto.activo.is_(True),
                Repuesto.stock <= 0,
            )
        )

        partial = self._count_orders("RECIBIDA_PARCIAL")
        approved = self._count_orders("APROBADA")

        return {
            "resumen": {
                "proveedores_activos": int(active_suppliers or 0),
                "ordenes_borrador": self._count_orders("BORRADOR"),
                "ordenes_enviadas": self._count_orders("ENVIADA"),
                "ordenes_aprobadas": approved,
                "ordenes_recepcion_parcial": partial,
                "ordenes_pendientes_recepcion": approved + partial,
                "compras_mes": float(purchase_total or 0),
                "stock_critico": int(critical_stock or 0),
                "sin_stock": int(no_stock or 0),
            },
            "reposicion": self.replenishment_suggestions(limit=20),
        }


class PurchaseRequisitionService:
    EDITABLE_STATUS = "BORRADOR"

    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _options():
        return (
            selectinload(PurchaseRequisition.items)
            .selectinload(PurchaseRequisitionItem.repuesto),
            selectinload(PurchaseRequisition.orden_compra),
        )

    def list(
        self,
        *,
        estado: str | None = None,
        prioridad: str | None = None,
    ):
        stmt = select(PurchaseRequisition).options(
            *self._options()
        )

        if estado:
            stmt = stmt.where(
                PurchaseRequisition.estado == estado
            )

        if prioridad:
            stmt = stmt.where(
                PurchaseRequisition.prioridad == prioridad
            )

        stmt = stmt.order_by(
            PurchaseRequisition.created_at.desc(),
            PurchaseRequisition.id.desc(),
        )
        return list(
            self.db.scalars(stmt).unique().all()
        )

    def get(self, requisition_id: int):
        stmt = (
            select(PurchaseRequisition)
            .options(*self._options())
            .where(
                PurchaseRequisition.id == requisition_id
            )
        )
        requisition = self.db.scalar(stmt)

        if requisition is None:
            raise NotFoundException(
                "Solicitud de compra",
                requisition_id,
            )

        return requisition

    def _next_number(self) -> str:
        last_id = self.db.scalar(
            select(
                sa.func.max(PurchaseRequisition.id)
            )
        ) or 0
        return f"SC-{last_id + 1:06d}"

    def _build_items(self, values):
        items = []

        for item in values:
            part = self.db.get(
                Repuesto,
                item.repuesto_id,
            )

            if part is None:
                raise NotFoundException(
                    "Repuesto",
                    item.repuesto_id,
                )

            items.append(
                PurchaseRequisitionItem(
                    repuesto_id=item.repuesto_id,
                    descripcion=item.descripcion.strip(),
                    cantidad=float(item.cantidad),
                    observaciones=(
                        item.observaciones or ""
                    ).strip() or None,
                    urgencia=item.urgencia,
                )
            )

        return items

    def create(self, data, current_user):
        requisition = PurchaseRequisition(
            numero=self._next_number(),
            estado="BORRADOR",
            prioridad=data.prioridad,
            centro_costo=(
                data.centro_costo or ""
            ).strip() or None,
            motivo=data.motivo.strip(),
            observaciones=(
                data.observaciones or ""
            ).strip() or None,
            solicitado_por_id=current_user.id,
            items=self._build_items(data.items),
        )

        self.db.add(requisition)
        self.db.commit()
        return self.get(requisition.id)

    def update(
        self,
        requisition_id: int,
        data: PurchaseRequisitionUpdate,
    ):
        requisition = self.get(requisition_id)

        if requisition.estado != self.EDITABLE_STATUS:
            raise ConflictException(
                "Solo una solicitud en borrador "
                "puede modificarse."
            )

        values = data.model_dump(exclude_unset=True)

        for field in (
            "prioridad",
            "centro_costo",
            "motivo",
            "observaciones",
        ):
            if field in values:
                value = values[field]
                if isinstance(value, str):
                    value = value.strip() or None
                setattr(requisition, field, value)

        if data.items is not None:
            requisition.items.clear()
            requisition.items = self._build_items(
                data.items
            )

        self.db.commit()
        return self.get(requisition.id)

    def submit(
        self,
        requisition_id: int,
        current_user,
    ):
        requisition = self.get(requisition_id)

        if requisition.estado != "BORRADOR":
            raise ConflictException(
                "Solo un borrador puede solicitarse."
            )

        if not requisition.items:
            raise ConflictException(
                "La solicitud debe contener ítems."
            )

        requisition.estado = "SOLICITADA"
        requisition.solicitada_en = datetime.utcnow()
        requisition.solicitado_por_id = current_user.id

        self.db.commit()
        return self.get(requisition.id)

    def approve(
        self,
        requisition_id: int,
        current_user,
    ):
        requisition = self.get(requisition_id)

        if requisition.estado != "SOLICITADA":
            raise ConflictException(
                "Solo una solicitud enviada "
                "puede aprobarse."
            )

        requisition.estado = "APROBADA"
        requisition.aprobada_en = datetime.utcnow()
        requisition.aprobado_por_id = current_user.id
        requisition.motivo_rechazo = None

        self.db.commit()
        return self.get(requisition.id)

    def reject(
        self,
        requisition_id: int,
        reason: str,
        current_user,
    ):
        requisition = self.get(requisition_id)

        if requisition.estado != "SOLICITADA":
            raise ConflictException(
                "Solo una solicitud enviada "
                "puede rechazarse."
            )

        requisition.estado = "RECHAZADA"
        requisition.rechazada_en = datetime.utcnow()
        requisition.rechazado_por_id = current_user.id
        requisition.motivo_rechazo = reason.strip()

        self.db.commit()
        return self.get(requisition.id)

    def cancel(
        self,
        requisition_id: int,
        current_user,
    ):
        requisition = self.get(requisition_id)

        if requisition.estado in {
            "CONVERTIDA_OC",
            "ANULADA",
        }:
            raise ConflictException(
                "La solicitud ya no puede anularse."
            )

        requisition.estado = "ANULADA"
        self.db.commit()
        return self.get(requisition.id)

    def convert(
        self,
        requisition_id: int,
        data: PurchaseRequisitionConvert,
        current_user,
    ):
        requisition = self.get(requisition_id)

        if requisition.estado != "APROBADA":
            raise ConflictException(
                "Solo una solicitud aprobada "
                "puede convertirse en OC."
            )

        supplier = self.db.get(
            Supplier,
            data.proveedor_id,
        )

        if supplier is None:
            raise NotFoundException(
                "Proveedor",
                data.proveedor_id,
            )

        purchase_items = []

        for request_item in requisition.items:
            catalog_item = self.db.scalar(
                select(SupplierPart).where(
                    SupplierPart.proveedor_id
                    == supplier.id,
                    SupplierPart.repuesto_id
                    == request_item.repuesto_id,
                )
            )

            unit_price = (
                float(catalog_item.precio_ultimo or 0)
                if catalog_item is not None
                else float(
                    request_item.repuesto.costo or 0
                )
            )

            total = round(
                float(request_item.cantidad)
                * unit_price,
                2,
            )

            purchase_items.append(
                PurchaseOrderItem(
                    repuesto_id=request_item.repuesto_id,
                    descripcion=request_item.descripcion,
                    cantidad=float(request_item.cantidad),
                    precio_unitario=unit_price,
                    descuento=0,
                    total=total,
                )
            )

        order = PurchaseOrder(
            numero=PurchaseOrderService(
                self.db
            )._next_number(),
            proveedor_id=supplier.id,
            estado="BORRADOR",
            fecha_entrega_estimada=(
                data.fecha_entrega_estimada
            ),
            observaciones=(
                data.observaciones
                or requisition.observaciones
                or ""
            ).strip() or None,
            descuento=0,
            created_by_id=current_user.id,
            items=purchase_items,
        )

        PurchaseOrderService(
            self.db
        )._recalculate(order)

        self.db.add(order)
        self.db.flush()

        requisition.estado = "CONVERTIDA_OC"
        requisition.convertida_en = datetime.utcnow()
        requisition.convertido_por_id = current_user.id
        requisition.orden_compra_id = order.id

        self.db.commit()
        return self.get(requisition.id)
