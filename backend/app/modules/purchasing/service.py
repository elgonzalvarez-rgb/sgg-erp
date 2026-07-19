import sqlalchemy as sa
from datetime import datetime, timedelta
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
    SupplierInvoice,
    SupplierPayment,
    SupplierPaymentSchedule,
    BankTransaction,
    PurchasingBudget,
    CashFlowScenario,
    CashFlowProjectionEntry,
    AccountingAccount,
    AccountingEntry,
    AccountingEntryLine,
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
    SupplierInvoiceCreate,
    SupplierInvoiceUpdate,
    SupplierPaymentCreate,
    SupplierPaymentScheduleCreate,
    BankTransactionCreate,
    PurchasingBudgetCreate,
    PurchasingBudgetUpdate,
    CashFlowScenarioCreate,
    CashFlowProjectionEntryCreate,
    AccountingAccountCreate,
    AccountingEntryCreate,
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


class AccountsPayableService:
    EDITABLE_STATUSES = {
        "PENDIENTE",
        "PARCIAL",
        "VENCIDA",
    }

    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _options():
        return (
            selectinload(SupplierInvoice.proveedor),
            selectinload(SupplierInvoice.orden_compra),
            selectinload(SupplierInvoice.pagos),
        )

    def _refresh_status(
        self,
        invoice: SupplierInvoice,
    ) -> None:
        invoice.pagado = round(
            sum(
                float(payment.monto or 0)
                for payment in invoice.pagos
            ),
            2,
        )
        invoice.saldo = round(
            max(
                float(invoice.total or 0)
                - float(invoice.pagado or 0),
                0,
            ),
            2,
        )

        if invoice.estado == "ANULADA":
            return

        if invoice.saldo <= 0.009:
            invoice.estado = "PAGADA"
        elif invoice.pagado > 0:
            invoice.estado = "PARCIAL"
        elif invoice.fecha_vencimiento < datetime.utcnow():
            invoice.estado = "VENCIDA"
        else:
            invoice.estado = "PENDIENTE"

    def _next_invoice_number(self) -> str:
        last_id = self.db.scalar(
            select(sa.func.max(SupplierInvoice.id))
        ) or 0
        return f"FP-{last_id + 1:06d}"

    def _next_payment_number(self) -> str:
        last_id = self.db.scalar(
            select(sa.func.max(SupplierPayment.id))
        ) or 0
        return f"PP-{last_id + 1:06d}"

    def list_invoices(
        self,
        *,
        estado: str | None = None,
        proveedor_id: int | None = None,
    ):
        stmt = select(SupplierInvoice).options(
            *self._options()
        )

        if estado:
            stmt = stmt.where(
                SupplierInvoice.estado == estado
            )

        if proveedor_id:
            stmt = stmt.where(
                SupplierInvoice.proveedor_id
                == proveedor_id
            )

        stmt = stmt.order_by(
            SupplierInvoice.fecha_vencimiento.asc(),
            SupplierInvoice.id.desc(),
        )

        invoices = list(
            self.db.scalars(stmt).unique().all()
        )

        changed = False
        for invoice in invoices:
            previous = invoice.estado
            self._refresh_status(invoice)
            changed = changed or previous != invoice.estado

        if changed:
            self.db.commit()

        return invoices

    def get_invoice(self, invoice_id: int):
        stmt = (
            select(SupplierInvoice)
            .options(*self._options())
            .where(
                SupplierInvoice.id == invoice_id
            )
        )
        invoice = self.db.scalar(stmt)

        if invoice is None:
            raise NotFoundException(
                "Factura de proveedor",
                invoice_id,
            )

        previous = invoice.estado
        self._refresh_status(invoice)

        if previous != invoice.estado:
            self.db.commit()

        return invoice

    def create_invoice(
        self,
        data: SupplierInvoiceCreate,
        current_user,
    ):
        supplier = self.db.get(
            Supplier,
            data.proveedor_id,
        )

        if supplier is None:
            raise NotFoundException(
                "Proveedor",
                data.proveedor_id,
            )

        if data.orden_compra_id is not None:
            order = self.db.get(
                PurchaseOrder,
                data.orden_compra_id,
            )
            if order is None:
                raise NotFoundException(
                    "Orden de compra",
                    data.orden_compra_id,
                )
            if order.proveedor_id != supplier.id:
                raise ConflictException(
                    "La orden de compra pertenece "
                    "a otro proveedor."
                )

        duplicate = self.db.scalar(
            select(SupplierInvoice).where(
                SupplierInvoice.proveedor_id
                == supplier.id,
                SupplierInvoice.folio
                == data.folio.strip(),
                SupplierInvoice.estado != "ANULADA",
            )
        )

        if duplicate is not None:
            raise ConflictException(
                "Ya existe una factura activa con "
                "ese folio para el proveedor."
            )

        expected_total = round(
            float(data.neto) + float(data.iva),
            2,
        )
        declared_total = round(float(data.total), 2)

        if abs(expected_total - declared_total) > 1:
            raise ConflictException(
                "El total debe coincidir con neto más IVA."
            )

        invoice = SupplierInvoice(
            numero_interno=self._next_invoice_number(),
            folio=data.folio.strip(),
            tipo_documento=data.tipo_documento,
            proveedor_id=supplier.id,
            orden_compra_id=data.orden_compra_id,
            fecha_emision=data.fecha_emision,
            fecha_vencimiento=data.fecha_vencimiento,
            neto=round(float(data.neto), 2),
            iva=round(float(data.iva), 2),
            total=declared_total,
            pagado=0,
            saldo=declared_total,
            estado=(
                "VENCIDA"
                if data.fecha_vencimiento
                < datetime.utcnow()
                else "PENDIENTE"
            ),
            referencia=(
                data.referencia or ""
            ).strip() or None,
            observaciones=(
                data.observaciones or ""
            ).strip() or None,
            registrado_por_id=current_user.id,
        )

        self.db.add(invoice)
        self.db.commit()
        return self.get_invoice(invoice.id)

    def update_invoice(
        self,
        invoice_id: int,
        data: SupplierInvoiceUpdate,
    ):
        invoice = self.get_invoice(invoice_id)

        if invoice.estado not in self.EDITABLE_STATUSES:
            raise ConflictException(
                "Solo una factura pendiente, parcial "
                "o vencida puede modificarse."
            )

        values = data.model_dump(exclude_unset=True)

        if "proveedor_id" in values:
            supplier = self.db.get(
                Supplier,
                values["proveedor_id"],
            )
            if supplier is None:
                raise NotFoundException(
                    "Proveedor",
                    values["proveedor_id"],
                )

        for field, value in values.items():
            if isinstance(value, str):
                value = value.strip() or None
            setattr(invoice, field, value)

        if (
            invoice.orden_compra_id is not None
            and invoice.proveedor_id is not None
        ):
            order = self.db.get(
                PurchaseOrder,
                invoice.orden_compra_id,
            )
            if order is None:
                raise NotFoundException(
                    "Orden de compra",
                    invoice.orden_compra_id,
                )
            if order.proveedor_id != invoice.proveedor_id:
                raise ConflictException(
                    "La orden seleccionada corresponde "
                    "a otro proveedor."
                )

        expected_total = round(
            float(invoice.neto or 0)
            + float(invoice.iva or 0),
            2,
        )
        invoice.total = round(
            float(invoice.total or expected_total),
            2,
        )

        if abs(expected_total - invoice.total) > 1:
            raise ConflictException(
                "El total debe coincidir con neto más IVA."
            )

        self._refresh_status(invoice)
        self.db.commit()
        return self.get_invoice(invoice.id)

    def register_payment(
        self,
        invoice_id: int,
        data: SupplierPaymentCreate,
        current_user,
    ):
        invoice = self.get_invoice(invoice_id)

        if invoice.estado in {
            "PAGADA",
            "ANULADA",
        }:
            raise ConflictException(
                "La factura no admite nuevos pagos."
            )

        amount = round(float(data.monto), 2)

        if amount > float(invoice.saldo or 0) + 0.009:
            raise ConflictException(
                "El pago supera el saldo pendiente."
            )

        payment = SupplierPayment(
            numero=self._next_payment_number(),
            factura_id=invoice.id,
            fecha_pago=(
                data.fecha_pago or datetime.utcnow()
            ),
            monto=amount,
            medio_pago=data.medio_pago,
            banco=(
                data.banco or ""
            ).strip() or None,
            referencia=(
                data.referencia or ""
            ).strip() or None,
            observaciones=(
                data.observaciones or ""
            ).strip() or None,
            registrado_por_id=current_user.id,
        )

        invoice.pagos.append(payment)
        self.db.flush()
        self._refresh_status(invoice)
        self.db.commit()
        return self.get_invoice(invoice.id)

    def cancel_invoice(
        self,
        invoice_id: int,
    ):
        invoice = self.get_invoice(invoice_id)

        if invoice.pagos:
            raise ConflictException(
                "No se puede anular una factura "
                "que contiene pagos."
            )

        invoice.estado = "ANULADA"
        invoice.saldo = 0
        self.db.commit()
        return self.get_invoice(invoice.id)

    def dashboard(self):
        now = datetime.utcnow()
        month_start = datetime(
            now.year,
            now.month,
            1,
        )
        seven_days = now + sa.text(
            "INTERVAL '7 day'"
        )

        invoices = self.list_invoices()
        active = [
            invoice
            for invoice in invoices
            if invoice.estado != "ANULADA"
        ]

        pending = [
            invoice
            for invoice in active
            if invoice.estado in {
                "PENDIENTE",
                "PARCIAL",
                "VENCIDA",
            }
        ]

        overdue = [
            invoice
            for invoice in pending
            if invoice.fecha_vencimiento < now
        ]

        due_soon = [
            invoice
            for invoice in pending
            if now <= invoice.fecha_vencimiento
            <= now.replace(
                day=now.day
            ) + __import__("datetime").timedelta(
                days=7
            )
        ]

        payments_month = self.db.scalar(
            select(
                sa.func.coalesce(
                    sa.func.sum(SupplierPayment.monto),
                    0,
                )
            ).where(
                SupplierPayment.fecha_pago >= month_start
            )
        )

        paid_invoices_month = self.db.scalar(
            select(
                sa.func.count(SupplierInvoice.id)
            ).where(
                SupplierInvoice.estado == "PAGADA",
                SupplierInvoice.updated_at >= month_start,
            )
        )

        upcoming = sorted(
            pending,
            key=lambda invoice: (
                invoice.fecha_vencimiento,
                invoice.id,
            ),
        )[:15]

        return {
            "resumen": {
                "total_pendiente": round(
                    sum(
                        float(invoice.saldo or 0)
                        for invoice in pending
                    ),
                    2,
                ),
                "total_vencido": round(
                    sum(
                        float(invoice.saldo or 0)
                        for invoice in overdue
                    ),
                    2,
                ),
                "vence_7_dias": round(
                    sum(
                        float(invoice.saldo or 0)
                        for invoice in due_soon
                    ),
                    2,
                ),
                "facturas_pendientes": len(pending),
                "facturas_vencidas": len(overdue),
                "facturas_pagadas_mes": int(
                    paid_invoices_month or 0
                ),
                "pagos_mes": float(
                    payments_month or 0
                ),
            },
            "proximos_vencimientos": upcoming,
        }


class ThreeWayMatchService:
    TOLERANCE_PERCENT = 2.0
    TOLERANCE_AMOUNT = 1000.0

    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _difference_percent(
        expected: float,
        actual: float,
    ) -> float:
        if abs(expected) <= 0.009:
            return 0.0 if abs(actual) <= 0.009 else 100.0

        return round(
            abs(actual - expected)
            / abs(expected)
            * 100,
            2,
        )

    def match_invoice(self, invoice_id: int):
        invoice = AccountsPayableService(
            self.db
        ).get_invoice(invoice_id)

        observations: list[str] = []
        lines: list[dict] = []

        if invoice.orden_compra_id is None:
            return {
                "factura_id": invoice.id,
                "factura_folio": invoice.folio,
                "factura_total": float(invoice.total or 0),
                "orden_compra_id": None,
                "orden_numero": None,
                "orden_total": 0,
                "total_recibido_valorizado": 0,
                "diferencia_factura_oc": float(
                    invoice.total or 0
                ),
                "diferencia_factura_recepcion": float(
                    invoice.total or 0
                ),
                "porcentaje_diferencia_oc": 100,
                "porcentaje_diferencia_recepcion": 100,
                "recepcion_completa": False,
                "proveedor_coincide": False,
                "resultado": "SIN_OC",
                "observaciones": [
                    "La factura no tiene una orden de compra asociada."
                ],
                "lineas": [],
            }

        order = PurchaseOrderService(
            self.db
        ).get(invoice.orden_compra_id)

        supplier_matches = (
            invoice.proveedor_id
            == order.proveedor_id
        )

        if not supplier_matches:
            observations.append(
                "El proveedor de la factura no coincide "
                "con el proveedor de la orden."
            )

        received_value = 0.0
        fully_received = True

        for item in order.items:
            ordered = float(item.cantidad or 0)
            received = float(
                item.cantidad_recibida or 0
            )
            pending = max(ordered - received, 0)
            unit_price = float(
                item.precio_unitario or 0
            )
            received_value += received * unit_price

            if pending > 0.0001:
                fully_received = False
                quantity_status = "PENDIENTE"
            elif received > ordered + 0.0001:
                quantity_status = "EXCESO"
                observations.append(
                    f"El ítem {item.descripcion} presenta "
                    "sobre-recepción."
                )
            else:
                quantity_status = "COMPLETO"

            lines.append(
                {
                    "orden_item_id": item.id,
                    "repuesto_id": item.repuesto_id,
                    "codigo": (
                        item.repuesto.codigo
                        if item.repuesto
                        else str(item.repuesto_id)
                    ),
                    "descripcion": item.descripcion,
                    "cantidad_ordenada": ordered,
                    "cantidad_recibida": received,
                    "cantidad_pendiente": pending,
                    "precio_unitario_oc": unit_price,
                    "total_oc": float(item.total or 0),
                    "estado_cantidad": quantity_status,
                }
            )

        order_total = float(order.total or 0)
        invoice_total = float(invoice.total or 0)
        received_value = round(received_value, 2)

        difference_order = round(
            invoice_total - order_total,
            2,
        )
        difference_receipt = round(
            invoice_total - received_value,
            2,
        )

        percent_order = self._difference_percent(
            order_total,
            invoice_total,
        )
        percent_receipt = self._difference_percent(
            received_value,
            invoice_total,
        )

        order_inside_tolerance = (
            abs(difference_order)
            <= self.TOLERANCE_AMOUNT
            or percent_order
            <= self.TOLERANCE_PERCENT
        )
        receipt_inside_tolerance = (
            abs(difference_receipt)
            <= self.TOLERANCE_AMOUNT
            or percent_receipt
            <= self.TOLERANCE_PERCENT
        )

        if not fully_received:
            observations.append(
                "La orden todavía tiene cantidades "
                "pendientes de recepción."
            )

        if not order_inside_tolerance:
            observations.append(
                "El total de la factura difiere del total "
                "de la orden fuera de tolerancia."
            )

        if not receipt_inside_tolerance:
            observations.append(
                "El total de la factura difiere del valor "
                "recibido fuera de tolerancia."
            )

        if (
            supplier_matches
            and fully_received
            and order_inside_tolerance
            and receipt_inside_tolerance
        ):
            result = "CONCILIADA"
        elif (
            not supplier_matches
            or percent_order > 10
            or percent_receipt > 10
        ):
            result = "BLOQUEADA"
        else:
            result = "ADVERTENCIA"

        return {
            "factura_id": invoice.id,
            "factura_folio": invoice.folio,
            "factura_total": invoice_total,
            "orden_compra_id": order.id,
            "orden_numero": order.numero,
            "orden_total": order_total,
            "total_recibido_valorizado": received_value,
            "diferencia_factura_oc": difference_order,
            "diferencia_factura_recepcion": (
                difference_receipt
            ),
            "porcentaje_diferencia_oc": percent_order,
            "porcentaje_diferencia_recepcion": (
                percent_receipt
            ),
            "recepcion_completa": fully_received,
            "proveedor_coincide": supplier_matches,
            "resultado": result,
            "observaciones": observations,
            "lineas": lines,
        }

    def summary(self):
        invoices = AccountsPayableService(
            self.db
        ).list_invoices()

        results = [
            self.match_invoice(invoice.id)
            for invoice in invoices
            if invoice.estado != "ANULADA"
        ]

        return {
            "conciliadas": sum(
                item["resultado"] == "CONCILIADA"
                for item in results
            ),
            "con_advertencias": sum(
                item["resultado"] == "ADVERTENCIA"
                for item in results
            ),
            "bloqueadas": sum(
                item["resultado"] == "BLOQUEADA"
                for item in results
            ),
            "sin_orden_compra": sum(
                item["resultado"] == "SIN_OC"
                for item in results
            ),
            "monto_con_diferencias": round(
                sum(
                    abs(
                        float(
                            item[
                                "diferencia_factura_oc"
                            ]
                        )
                    )
                    for item in results
                    if item["resultado"]
                    in {
                        "ADVERTENCIA",
                        "BLOQUEADA",
                        "SIN_OC",
                    }
                ),
                2,
            ),
            "resultados": results,
        }


class SupplierPaymentScheduleService:
    ACTIVE_STATES = {
        "PENDIENTE_APROBACION",
        "APROBADA",
    }

    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _options():
        return (
            selectinload(
                SupplierPaymentSchedule.factura
            ).selectinload(
                SupplierInvoice.proveedor
            ),
            selectinload(
                SupplierPaymentSchedule.factura
            ).selectinload(
                SupplierInvoice.pagos
            ),
        )

    def _next_number(self) -> str:
        last_id = self.db.scalar(
            select(
                sa.func.max(
                    SupplierPaymentSchedule.id
                )
            )
        ) or 0
        return f"PRP-{last_id + 1:06d}"

    def list(
        self,
        *,
        estado: str | None = None,
    ):
        stmt = select(
            SupplierPaymentSchedule
        ).options(*self._options())

        if estado:
            stmt = stmt.where(
                SupplierPaymentSchedule.estado
                == estado
            )

        stmt = stmt.order_by(
            SupplierPaymentSchedule.fecha_programada.asc(),
            SupplierPaymentSchedule.id.desc(),
        )

        return list(
            self.db.scalars(stmt).unique().all()
        )

    def get(self, schedule_id: int):
        stmt = (
            select(SupplierPaymentSchedule)
            .options(*self._options())
            .where(
                SupplierPaymentSchedule.id
                == schedule_id
            )
        )
        schedule = self.db.scalar(stmt)

        if schedule is None:
            raise NotFoundException(
                "Programación de pago",
                schedule_id,
            )

        return schedule

    def _scheduled_active_amount(
        self,
        invoice_id: int,
    ) -> float:
        value = self.db.scalar(
            select(
                sa.func.coalesce(
                    sa.func.sum(
                        SupplierPaymentSchedule
                        .monto_programado
                    ),
                    0,
                )
            ).where(
                SupplierPaymentSchedule.factura_id
                == invoice_id,
                SupplierPaymentSchedule.estado.in_(
                    self.ACTIVE_STATES
                ),
            )
        )
        return float(value or 0)

    def create(
        self,
        data: SupplierPaymentScheduleCreate,
        current_user,
    ):
        invoice = AccountsPayableService(
            self.db
        ).get_invoice(data.factura_id)

        if invoice.estado in {
            "PAGADA",
            "ANULADA",
        }:
            raise ConflictException(
                "La factura no admite programación "
                "de nuevos pagos."
            )

        amount = round(
            float(data.monto_programado),
            2,
        )
        already_scheduled = (
            self._scheduled_active_amount(
                invoice.id
            )
        )
        available = round(
            float(invoice.saldo or 0)
            - already_scheduled,
            2,
        )

        if amount > available + 0.009:
            raise ConflictException(
                "El monto programado supera el saldo "
                "disponible no programado."
            )

        schedule = SupplierPaymentSchedule(
            numero=self._next_number(),
            factura_id=invoice.id,
            fecha_programada=data.fecha_programada,
            monto_programado=amount,
            medio_pago=data.medio_pago,
            banco=(
                data.banco or ""
            ).strip() or None,
            cuenta_destino=(
                data.cuenta_destino or ""
            ).strip() or None,
            referencia=(
                data.referencia or ""
            ).strip() or None,
            observaciones=(
                data.observaciones or ""
            ).strip() or None,
            estado="PENDIENTE_APROBACION",
            solicitado_por_id=current_user.id,
        )

        self.db.add(schedule)
        self.db.commit()
        return self.get(schedule.id)

    def approve(
        self,
        schedule_id: int,
        current_user,
    ):
        schedule = self.get(schedule_id)

        if (
            schedule.estado
            != "PENDIENTE_APROBACION"
        ):
            raise ConflictException(
                "Solo una programación pendiente "
                "puede aprobarse."
            )

        if (
            schedule.solicitado_por_id
            == current_user.id
        ):
            raise ConflictException(
                "El mismo usuario que solicita "
                "no puede aprobar el pago."
            )

        invoice = AccountsPayableService(
            self.db
        ).get_invoice(schedule.factura_id)

        if (
            float(schedule.monto_programado)
            > float(invoice.saldo or 0) + 0.009
        ):
            raise ConflictException(
                "El saldo actual de la factura es "
                "inferior al pago programado."
            )

        schedule.estado = "APROBADA"
        schedule.aprobado_por_id = current_user.id
        schedule.aprobado_en = datetime.utcnow()
        schedule.motivo_rechazo = None

        self.db.commit()
        return self.get(schedule.id)

    def reject(
        self,
        schedule_id: int,
        reason: str,
        current_user,
    ):
        schedule = self.get(schedule_id)

        if schedule.estado not in {
            "PENDIENTE_APROBACION",
            "APROBADA",
        }:
            raise ConflictException(
                "La programación ya no puede "
                "ser rechazada."
            )

        schedule.estado = "RECHAZADA"
        schedule.rechazado_por_id = current_user.id
        schedule.rechazado_en = datetime.utcnow()
        schedule.motivo_rechazo = reason.strip()

        self.db.commit()
        return self.get(schedule.id)

    def execute(
        self,
        schedule_id: int,
        current_user,
    ):
        schedule = self.get(schedule_id)

        if schedule.estado != "APROBADA":
            raise ConflictException(
                "Solo un pago aprobado puede ejecutarse."
            )

        invoice = AccountsPayableService(
            self.db
        ).get_invoice(schedule.factura_id)

        if (
            float(schedule.monto_programado)
            > float(invoice.saldo or 0) + 0.009
        ):
            raise ConflictException(
                "El monto aprobado supera el saldo "
                "actual de la factura."
            )

        updated_invoice = AccountsPayableService(
            self.db
        ).register_payment(
            invoice.id,
            SupplierPaymentCreate(
                fecha_pago=datetime.utcnow(),
                monto=float(
                    schedule.monto_programado
                ),
                medio_pago=schedule.medio_pago,
                banco=schedule.banco,
                referencia=(
                    schedule.referencia
                    or schedule.numero
                ),
                observaciones=(
                    "Pago ejecutado desde "
                    f"programación {schedule.numero}."
                ),
            ),
            current_user,
        )

        payment = max(
            updated_invoice.pagos,
            key=lambda item: item.id,
        )

        schedule = self.get(schedule_id)
        schedule.estado = "EJECUTADA"
        schedule.ejecutado_por_id = current_user.id
        schedule.ejecutado_en = datetime.utcnow()
        schedule.pago_id = payment.id

        self.db.commit()
        return self.get(schedule.id)

    def cancel(
        self,
        schedule_id: int,
    ):
        schedule = self.get(schedule_id)

        if schedule.estado in {
            "EJECUTADA",
            "RECHAZADA",
            "ANULADA",
        }:
            raise ConflictException(
                "La programación ya no puede anularse."
            )

        schedule.estado = "ANULADA"
        self.db.commit()
        return self.get(schedule.id)

    def dashboard(self):
        schedules = self.list()
        now = datetime.utcnow()
        today = now.date()
        week_end = now + timedelta(days=7)

        active_week = [
            item
            for item in schedules
            if item.estado
            in {
                "PENDIENTE_APROBACION",
                "APROBADA",
            }
            and now
            <= item.fecha_programada
            <= week_end
        ]

        return {
            "resumen": {
                "pendientes_aprobacion": sum(
                    item.estado
                    == "PENDIENTE_APROBACION"
                    for item in schedules
                ),
                "aprobados": sum(
                    item.estado == "APROBADA"
                    for item in schedules
                ),
                "programados_hoy": sum(
                    item.estado
                    in {
                        "PENDIENTE_APROBACION",
                        "APROBADA",
                    }
                    and item.fecha_programada.date()
                    == today
                    for item in schedules
                ),
                "vencidos_sin_ejecutar": sum(
                    item.estado
                    in {
                        "PENDIENTE_APROBACION",
                        "APROBADA",
                    }
                    and item.fecha_programada < now
                    for item in schedules
                ),
                "monto_pendiente_aprobacion": round(
                    sum(
                        float(
                            item.monto_programado
                        )
                        for item in schedules
                        if item.estado
                        == "PENDIENTE_APROBACION"
                    ),
                    2,
                ),
                "monto_aprobado": round(
                    sum(
                        float(
                            item.monto_programado
                        )
                        for item in schedules
                        if item.estado == "APROBADA"
                    ),
                    2,
                ),
                "monto_programado_semana": round(
                    sum(
                        float(
                            item.monto_programado
                        )
                        for item in active_week
                    ),
                    2,
                ),
            },
            "programaciones": schedules,
        }


class TreasuryService:
    OPEN_INVOICE_STATES = {
        "PENDIENTE",
        "PARCIAL",
        "VENCIDA",
    }
    ACTIVE_SCHEDULE_STATES = {
        "PENDIENTE_APROBACION",
        "APROBADA",
    }

    def __init__(self, db: Session):
        self.db = db

    def dashboard(self, *, days: int = 30):
        now = datetime.utcnow()
        period_end = now + timedelta(days=days)
        week_end = now + timedelta(days=7)
        month_start = datetime(
            now.year,
            now.month,
            1,
        )

        invoices = AccountsPayableService(
            self.db
        ).list_invoices()
        schedules = SupplierPaymentScheduleService(
            self.db
        ).list()

        open_invoices = [
            invoice
            for invoice in invoices
            if invoice.estado
            in self.OPEN_INVOICE_STATES
        ]
        active_schedules = [
            schedule
            for schedule in schedules
            if schedule.estado
            in self.ACTIVE_SCHEDULE_STATES
        ]

        scheduled_by_invoice: dict[int, float] = {}
        for schedule in active_schedules:
            scheduled_by_invoice[
                schedule.factura_id
            ] = (
                scheduled_by_invoice.get(
                    schedule.factura_id,
                    0,
                )
                + float(schedule.monto_programado)
            )

        daily: dict[str, dict] = {}

        def day_row(value: datetime) -> dict:
            key = value.date().isoformat()
            return daily.setdefault(
                key,
                {
                    "fecha": key,
                    "pendiente_facturas": 0,
                    "pagos_programados": 0,
                    "pagos_aprobados": 0,
                    "pagos_ejecutados": 0,
                    "salida_proyectada": 0,
                },
            )

        for invoice in open_invoices:
            if invoice.fecha_vencimiento > period_end:
                continue

            scheduled = scheduled_by_invoice.get(
                invoice.id,
                0,
            )
            unscheduled = max(
                float(invoice.saldo or 0)
                - scheduled,
                0,
            )
            if unscheduled > 0:
                day_row(
                    invoice.fecha_vencimiento
                )["pendiente_facturas"] += unscheduled

        for schedule in schedules:
            if schedule.fecha_programada > period_end:
                continue

            row = day_row(schedule.fecha_programada)
            amount = float(schedule.monto_programado)

            if schedule.estado == "PENDIENTE_APROBACION":
                row["pagos_programados"] += amount
            elif schedule.estado == "APROBADA":
                row["pagos_aprobados"] += amount
            elif schedule.estado == "EJECUTADA":
                row["pagos_ejecutados"] += amount

        for row in daily.values():
            row["salida_proyectada"] = round(
                row["pendiente_facturas"]
                + row["pagos_programados"]
                + row["pagos_aprobados"],
                2,
            )
            for key in (
                "pendiente_facturas",
                "pagos_programados",
                "pagos_aprobados",
                "pagos_ejecutados",
            ):
                row[key] = round(
                    float(row[key]),
                    2,
                )

        supplier_rows: dict[int, dict] = {}

        for invoice in open_invoices:
            supplier = invoice.proveedor
            if supplier is None:
                continue

            row = supplier_rows.setdefault(
                supplier.id,
                {
                    "proveedor_id": supplier.id,
                    "proveedor": supplier.razon_social,
                    "pendiente": 0,
                    "vencido": 0,
                    "programado": 0,
                    "facturas_abiertas": 0,
                },
            )
            balance = float(invoice.saldo or 0)
            row["pendiente"] += balance
            row["facturas_abiertas"] += 1

            if invoice.fecha_vencimiento < now:
                row["vencido"] += balance

        for schedule in active_schedules:
            invoice = schedule.factura
            if invoice is None or invoice.proveedor is None:
                continue

            supplier = invoice.proveedor
            row = supplier_rows.setdefault(
                supplier.id,
                {
                    "proveedor_id": supplier.id,
                    "proveedor": supplier.razon_social,
                    "pendiente": 0,
                    "vencido": 0,
                    "programado": 0,
                    "facturas_abiertas": 0,
                },
            )
            row["programado"] += float(
                schedule.monto_programado
            )

        exposure = []
        for row in supplier_rows.values():
            for key in (
                "pendiente",
                "vencido",
                "programado",
            ):
                row[key] = round(float(row[key]), 2)
            exposure.append(row)

        exposure.sort(
            key=lambda item: (
                -item["pendiente"],
                item["proveedor"],
            )
        )

        payments_month = sum(
            float(schedule.monto_programado)
            for schedule in schedules
            if schedule.estado == "EJECUTADA"
            and schedule.ejecutado_en
            and schedule.ejecutado_en >= month_start
        )

        return {
            "resumen": {
                "cuentas_por_pagar": round(
                    sum(
                        float(invoice.saldo or 0)
                        for invoice in open_invoices
                    ),
                    2,
                ),
                "deuda_vencida": round(
                    sum(
                        float(invoice.saldo or 0)
                        for invoice in open_invoices
                        if invoice.fecha_vencimiento < now
                    ),
                    2,
                ),
                "pagos_programados_7_dias": round(
                    sum(
                        float(schedule.monto_programado)
                        for schedule in active_schedules
                        if now
                        <= schedule.fecha_programada
                        <= week_end
                    ),
                    2,
                ),
                "pagos_programados_30_dias": round(
                    sum(
                        float(schedule.monto_programado)
                        for schedule in active_schedules
                        if now
                        <= schedule.fecha_programada
                        <= period_end
                    ),
                    2,
                ),
                "pagos_ejecutados_mes": round(
                    payments_month,
                    2,
                ),
                "facturas_abiertas": len(open_invoices),
                "proveedores_con_deuda": len(
                    supplier_rows
                ),
            },
            "flujo_diario": sorted(
                daily.values(),
                key=lambda item: item["fecha"],
            ),
            "exposicion_proveedores": exposure[:20],
        }


class BankReconciliationService:
    def __init__(self, db: Session):
        self.db = db

    def list_transactions(
        self,
        *,
        estado: str | None = None,
    ):
        stmt = select(BankTransaction)

        if estado:
            stmt = stmt.where(
                BankTransaction.estado == estado
            )

        stmt = stmt.order_by(
            BankTransaction.fecha.desc(),
            BankTransaction.id.desc(),
        )
        return list(self.db.scalars(stmt).all())

    def get_transaction(self, transaction_id: int):
        transaction = self.db.get(
            BankTransaction,
            transaction_id,
        )
        if transaction is None:
            raise NotFoundException(
                "Movimiento bancario",
                transaction_id,
            )
        return transaction

    def create_transaction(
        self,
        data: BankTransactionCreate,
    ):
        if abs(float(data.monto)) <= 0.009:
            raise ConflictException(
                "El monto no puede ser cero."
            )

        transaction = BankTransaction(
            cuenta=data.cuenta.strip(),
            banco=data.banco.strip(),
            fecha=data.fecha,
            descripcion=data.descripcion.strip(),
            referencia=(
                data.referencia or ""
            ).strip() or None,
            monto=round(float(data.monto), 2),
            tipo=data.tipo,
            estado="PENDIENTE",
            observaciones=(
                data.observaciones or ""
            ).strip() or None,
        )

        self.db.add(transaction)
        self.db.commit()
        self.db.refresh(transaction)
        return transaction

    def candidates(
        self,
        transaction_id: int,
        *,
        limit: int = 10,
    ):
        transaction = self.get_transaction(
            transaction_id
        )

        if transaction.tipo != "EGRESO":
            return []

        reconciled_payment_ids = select(
            BankTransaction.pago_proveedor_id
        ).where(
            BankTransaction.pago_proveedor_id.is_not(
                None
            )
        )

        stmt = (
            select(
                SupplierPayment,
                SupplierInvoice,
                Supplier,
            )
            .join(
                SupplierInvoice,
                SupplierInvoice.id
                == SupplierPayment.factura_id,
            )
            .join(
                Supplier,
                Supplier.id
                == SupplierInvoice.proveedor_id,
            )
            .where(
                SupplierPayment.id.not_in(
                    reconciled_payment_ids
                )
            )
        )

        rows = self.db.execute(stmt).all()
        result = []

        for payment, invoice, supplier in rows:
            amount_difference = round(
                abs(
                    float(transaction.monto)
                    - float(payment.monto)
                ),
                2,
            )
            days_difference = abs(
                (
                    transaction.fecha.date()
                    - payment.fecha_pago.date()
                ).days
            )

            reference_bonus = 0
            if (
                transaction.referencia
                and payment.referencia
                and transaction.referencia.lower()
                in payment.referencia.lower()
            ):
                reference_bonus = 25

            amount_score = max(
                0,
                60
                - (
                    amount_difference
                    / max(
                        abs(float(payment.monto)),
                        1,
                    )
                    * 60
                ),
            )
            date_score = max(
                0,
                15 - days_difference,
            )
            score = round(
                amount_score
                + date_score
                + reference_bonus,
                2,
            )

            result.append(
                {
                    "pago_id": payment.id,
                    "numero_pago": payment.numero,
                    "factura_folio": invoice.folio,
                    "proveedor": supplier.razon_social,
                    "fecha_pago": payment.fecha_pago,
                    "monto": float(payment.monto),
                    "referencia": payment.referencia,
                    "diferencia_monto": amount_difference,
                    "diferencia_dias": days_difference,
                    "puntaje": score,
                }
            )

        result.sort(
            key=lambda item: (
                -item["puntaje"],
                item["diferencia_monto"],
                item["diferencia_dias"],
            )
        )
        return result[:limit]

    def reconcile(
        self,
        transaction_id: int,
        payment_id: int,
        current_user,
    ):
        transaction = self.get_transaction(
            transaction_id
        )

        if transaction.estado == "CONCILIADO":
            raise ConflictException(
                "El movimiento ya fue conciliado."
            )

        payment = self.db.get(
            SupplierPayment,
            payment_id,
        )
        if payment is None:
            raise NotFoundException(
                "Pago de proveedor",
                payment_id,
            )

        existing = self.db.scalar(
            select(BankTransaction).where(
                BankTransaction.pago_proveedor_id
                == payment.id
            )
        )
        if existing is not None:
            raise ConflictException(
                "El pago ya está conciliado con "
                "otro movimiento bancario."
            )

        tolerance = max(
            1000,
            abs(float(payment.monto)) * 0.02,
        )
        difference = abs(
            float(transaction.monto)
            - float(payment.monto)
        )

        transaction.pago_proveedor_id = payment.id
        transaction.conciliado_por_id = current_user.id
        transaction.conciliado_en = datetime.utcnow()
        transaction.estado = (
            "CONCILIADO"
            if difference <= tolerance
            else "OBSERVADO"
        )

        self.db.commit()
        self.db.refresh(transaction)
        return transaction

    def unmatch(
        self,
        transaction_id: int,
    ):
        transaction = self.get_transaction(
            transaction_id
        )

        transaction.pago_proveedor_id = None
        transaction.conciliado_por_id = None
        transaction.conciliado_en = None
        transaction.estado = "PENDIENTE"

        self.db.commit()
        self.db.refresh(transaction)
        return transaction

    def dashboard(self):
        now = datetime.utcnow()
        month_start = datetime(
            now.year,
            now.month,
            1,
        )
        transactions = self.list_transactions()

        reconciled_ids = {
            item.pago_proveedor_id
            for item in transactions
            if item.pago_proveedor_id is not None
        }

        all_payments = list(
            self.db.scalars(
                select(SupplierPayment)
            ).all()
        )

        return {
            "resumen": {
                "movimientos_pendientes": sum(
                    item.estado == "PENDIENTE"
                    for item in transactions
                ),
                "movimientos_conciliados": sum(
                    item.estado == "CONCILIADO"
                    for item in transactions
                ),
                "movimientos_observados": sum(
                    item.estado == "OBSERVADO"
                    for item in transactions
                ),
                "monto_pendiente": round(
                    sum(
                        abs(float(item.monto))
                        for item in transactions
                        if item.estado == "PENDIENTE"
                    ),
                    2,
                ),
                "monto_conciliado_mes": round(
                    sum(
                        abs(float(item.monto))
                        for item in transactions
                        if item.estado
                        in {"CONCILIADO", "OBSERVADO"}
                        and item.conciliado_en
                        and item.conciliado_en
                        >= month_start
                    ),
                    2,
                ),
                "pagos_sin_conciliar": sum(
                    payment.id not in reconciled_ids
                    for payment in all_payments
                ),
            },
            "movimientos": transactions,
        }


class PurchasingReportsService:
    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _period_bounds(period: str):
        try:
            year_text, month_text = period.split("-")
            year = int(year_text)
            month = int(month_text)
            start = datetime(year, month, 1)
        except (ValueError, TypeError):
            raise ConflictException(
                "El período debe usar formato YYYY-MM."
            )

        if month == 12:
            end = datetime(year + 1, 1, 1)
        else:
            end = datetime(year, month + 1, 1)

        return start, end

    def monthly(self, period: str):
        start, end = self._period_bounds(period)

        orders = list(
            self.db.scalars(
                select(PurchaseOrder)
                .options(
                    selectinload(
                        PurchaseOrder.proveedor
                    )
                )
                .where(
                    PurchaseOrder.fecha_emision >= start,
                    PurchaseOrder.fecha_emision < end,
                    PurchaseOrder.estado != "ANULADA",
                )
            ).unique().all()
        )

        invoices = list(
            self.db.scalars(
                select(SupplierInvoice)
                .options(
                    selectinload(
                        SupplierInvoice.proveedor
                    ),
                    selectinload(
                        SupplierInvoice.pagos
                    ),
                )
                .where(
                    SupplierInvoice.fecha_emision >= start,
                    SupplierInvoice.fecha_emision < end,
                    SupplierInvoice.estado != "ANULADA",
                )
            ).unique().all()
        )

        payments = list(
            self.db.scalars(
                select(SupplierPayment).where(
                    SupplierPayment.fecha_pago >= start,
                    SupplierPayment.fecha_pago < end,
                )
            ).all()
        )

        bank_transactions = list(
            self.db.scalars(
                select(BankTransaction).where(
                    BankTransaction.conciliado_en >= start,
                    BankTransaction.conciliado_en < end,
                    BankTransaction.estado.in_(
                        {"CONCILIADO", "OBSERVADO"}
                    ),
                )
            ).all()
        )

        supplier_rows: dict[int, dict] = {}

        for order in orders:
            supplier = order.proveedor
            if supplier is None:
                continue

            row = supplier_rows.setdefault(
                supplier.id,
                {
                    "proveedor_id": supplier.id,
                    "proveedor": supplier.razon_social,
                    "compras": 0,
                    "facturado": 0,
                    "pagado": 0,
                    "saldo": 0,
                    "facturas": 0,
                },
            )
            row["compras"] += float(order.total or 0)

        for invoice in invoices:
            supplier = invoice.proveedor
            if supplier is None:
                continue

            row = supplier_rows.setdefault(
                supplier.id,
                {
                    "proveedor_id": supplier.id,
                    "proveedor": supplier.razon_social,
                    "compras": 0,
                    "facturado": 0,
                    "pagado": 0,
                    "saldo": 0,
                    "facturas": 0,
                },
            )
            row["facturado"] += float(invoice.total or 0)
            row["pagado"] += float(invoice.pagado or 0)
            row["saldo"] += float(invoice.saldo or 0)
            row["facturas"] += 1

        suppliers = []
        for row in supplier_rows.values():
            for key in (
                "compras",
                "facturado",
                "pagado",
                "saldo",
            ):
                row[key] = round(float(row[key]), 2)
            suppliers.append(row)

        suppliers.sort(
            key=lambda item: (
                -item["facturado"],
                item["proveedor"],
            )
        )

        open_invoices = [
            invoice
            for invoice in invoices
            if invoice.estado
            in {"PENDIENTE", "PARCIAL", "VENCIDA"}
        ]

        return {
            "resumen": {
                "periodo": period,
                "compras_emitidas": round(
                    sum(float(order.total or 0) for order in orders),
                    2,
                ),
                "facturado_proveedores": round(
                    sum(float(invoice.total or 0) for invoice in invoices),
                    2,
                ),
                "pagos_ejecutados": round(
                    sum(float(payment.monto or 0) for payment in payments),
                    2,
                ),
                "saldo_pendiente": round(
                    sum(float(invoice.saldo or 0) for invoice in open_invoices),
                    2,
                ),
                "deuda_vencida": round(
                    sum(
                        float(invoice.saldo or 0)
                        for invoice in open_invoices
                        if invoice.fecha_vencimiento < datetime.utcnow()
                    ),
                    2,
                ),
                "movimientos_bancarios_conciliados": round(
                    sum(
                        abs(float(item.monto or 0))
                        for item in bank_transactions
                    ),
                    2,
                ),
                "ordenes_emitidas": len(orders),
                "facturas_registradas": len(invoices),
                "pagos_registrados": len(payments),
            },
            "proveedores": suppliers,
        }


class PurchasingBudgetService:
    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _options():
        return (
            selectinload(PurchasingBudget.proveedor),
        )

    @staticmethod
    def _period_bounds(year: int, month: int):
        start = datetime(year, month, 1)

        if month == 12:
            end = datetime(year + 1, 1, 1)
        else:
            end = datetime(year, month + 1, 1)

        return start, end

    def list(
        self,
        *,
        year: int | None = None,
        month: int | None = None,
        active_only: bool = False,
    ):
        stmt = select(PurchasingBudget).options(
            *self._options()
        )

        if year is not None:
            stmt = stmt.where(
                PurchasingBudget.anio == year
            )

        if month is not None:
            stmt = stmt.where(
                PurchasingBudget.mes == month
            )

        if active_only:
            stmt = stmt.where(
                PurchasingBudget.estado == "ACTIVO"
            )

        stmt = stmt.order_by(
            PurchasingBudget.anio.desc(),
            PurchasingBudget.mes.desc(),
            PurchasingBudget.nombre.asc(),
        )

        return list(
            self.db.scalars(stmt).unique().all()
        )

    def get(self, budget_id: int):
        stmt = (
            select(PurchasingBudget)
            .options(*self._options())
            .where(
                PurchasingBudget.id == budget_id
            )
        )
        budget = self.db.scalar(stmt)

        if budget is None:
            raise NotFoundException(
                "Presupuesto",
                budget_id,
            )

        return budget

    def create(
        self,
        data: PurchasingBudgetCreate,
        current_user,
    ):
        if data.proveedor_id is not None:
            supplier = self.db.get(
                Supplier,
                data.proveedor_id,
            )
            if supplier is None:
                raise NotFoundException(
                    "Proveedor",
                    data.proveedor_id,
                )

        duplicate = self.db.scalar(
            select(PurchasingBudget).where(
                PurchasingBudget.anio == data.anio,
                PurchasingBudget.mes == data.mes,
                PurchasingBudget.nombre
                == data.nombre.strip(),
                PurchasingBudget.estado == "ACTIVO",
            )
        )

        if duplicate is not None:
            raise ConflictException(
                "Ya existe un presupuesto activo "
                "con ese nombre para el período."
            )

        budget = PurchasingBudget(
            nombre=data.nombre.strip(),
            anio=data.anio,
            mes=data.mes,
            proveedor_id=data.proveedor_id,
            centro_costo=(
                data.centro_costo or ""
            ).strip() or None,
            categoria=(
                data.categoria or ""
            ).strip() or None,
            monto_presupuestado=round(
                float(data.monto_presupuestado),
                2,
            ),
            umbral_alerta=float(
                data.umbral_alerta
            ),
            estado="ACTIVO",
            observaciones=(
                data.observaciones or ""
            ).strip() or None,
            creado_por_id=current_user.id,
        )

        self.db.add(budget)
        self.db.commit()
        return self.get(budget.id)

    def update(
        self,
        budget_id: int,
        data: PurchasingBudgetUpdate,
    ):
        budget = self.get(budget_id)
        values = data.model_dump(exclude_unset=True)

        if "proveedor_id" in values:
            supplier_id = values["proveedor_id"]
            if supplier_id is not None:
                supplier = self.db.get(
                    Supplier,
                    supplier_id,
                )
                if supplier is None:
                    raise NotFoundException(
                        "Proveedor",
                        supplier_id,
                    )

        for field, value in values.items():
            if isinstance(value, str):
                value = value.strip() or None
            setattr(budget, field, value)

        self.db.commit()
        return self.get(budget.id)

    def deactivate(self, budget_id: int):
        budget = self.get(budget_id)
        budget.estado = "INACTIVO"
        self.db.commit()
        return self.get(budget.id)

    def dashboard(self, year: int, month: int):
        start, end = self._period_bounds(
            year,
            month,
        )
        budgets = self.list(
            year=year,
            month=month,
            active_only=True,
        )

        invoices = list(
            self.db.scalars(
                select(SupplierInvoice).where(
                    SupplierInvoice.fecha_emision
                    >= start,
                    SupplierInvoice.fecha_emision
                    < end,
                    SupplierInvoice.estado != "ANULADA",
                )
            ).all()
        )

        total_all = sum(
            float(invoice.total or 0)
            for invoice in invoices
        )
        totals_by_supplier: dict[int, float] = {}

        for invoice in invoices:
            totals_by_supplier[
                invoice.proveedor_id
            ] = (
                totals_by_supplier.get(
                    invoice.proveedor_id,
                    0,
                )
                + float(invoice.total or 0)
            )

        lines = []

        for budget in budgets:
            executed = (
                totals_by_supplier.get(
                    budget.proveedor_id,
                    0,
                )
                if budget.proveedor_id is not None
                else total_all
            )
            planned = float(
                budget.monto_presupuestado or 0
            )
            available = round(
                planned - executed,
                2,
            )
            percentage = (
                round(
                    executed / planned * 100,
                    2,
                )
                if planned > 0
                else 0
            )

            if percentage > 100:
                control_status = "EXCEDIDO"
            elif percentage >= float(
                budget.umbral_alerta
            ):
                control_status = "ALERTA"
            else:
                control_status = "NORMAL"

            lines.append(
                {
                    "presupuesto_id": budget.id,
                    "nombre": budget.nombre,
                    "proveedor": (
                        budget.proveedor.razon_social
                        if budget.proveedor
                        else None
                    ),
                    "centro_costo": budget.centro_costo,
                    "categoria": budget.categoria,
                    "presupuestado": round(
                        planned,
                        2,
                    ),
                    "ejecutado": round(
                        executed,
                        2,
                    ),
                    "disponible": available,
                    "porcentaje_ejecucion": percentage,
                    "estado_control": control_status,
                }
            )

        planned_total = sum(
            item["presupuestado"]
            for item in lines
        )
        executed_total = sum(
            item["ejecutado"]
            for item in lines
        )

        return {
            "resumen": {
                "periodo": (
                    f"{year:04d}-{month:02d}"
                ),
                "presupuestado_total": round(
                    planned_total,
                    2,
                ),
                "ejecutado_total": round(
                    executed_total,
                    2,
                ),
                "disponible_total": round(
                    planned_total - executed_total,
                    2,
                ),
                "porcentaje_ejecucion": (
                    round(
                        executed_total
                        / planned_total
                        * 100,
                        2,
                    )
                    if planned_total > 0
                    else 0
                ),
                "partidas_normales": sum(
                    item["estado_control"]
                    == "NORMAL"
                    for item in lines
                ),
                "partidas_en_alerta": sum(
                    item["estado_control"]
                    == "ALERTA"
                    for item in lines
                ),
                "partidas_excedidas": sum(
                    item["estado_control"]
                    == "EXCEDIDO"
                    for item in lines
                ),
            },
            "partidas": sorted(
                lines,
                key=lambda item: (
                    -item[
                        "porcentaje_ejecucion"
                    ],
                    item["nombre"],
                ),
            ),
        }


class CashFlowProjectionService:
    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _options():
        return (
            selectinload(
                CashFlowScenario.movimientos
            ),
        )

    def list_scenarios(self):
        stmt = (
            select(CashFlowScenario)
            .options(*self._options())
            .where(
                CashFlowScenario.estado == "ACTIVO"
            )
            .order_by(
                CashFlowScenario.id.desc()
            )
        )
        return list(
            self.db.scalars(stmt).unique().all()
        )

    def get_scenario(self, scenario_id: int):
        stmt = (
            select(CashFlowScenario)
            .options(*self._options())
            .where(
                CashFlowScenario.id == scenario_id
            )
        )
        scenario = self.db.scalar(stmt)

        if scenario is None:
            raise NotFoundException(
                "Escenario de flujo de caja",
                scenario_id,
            )

        return scenario

    def create_scenario(
        self,
        data: CashFlowScenarioCreate,
        current_user,
    ):
        scenario = CashFlowScenario(
            nombre=data.nombre.strip(),
            descripcion=(
                data.descripcion or ""
            ).strip() or None,
            saldo_inicial=round(
                float(data.saldo_inicial),
                2,
            ),
            horizonte_dias=data.horizonte_dias,
            estado="ACTIVO",
            creado_por_id=current_user.id,
        )

        self.db.add(scenario)
        self.db.commit()
        return self.get_scenario(scenario.id)

    def add_entry(
        self,
        scenario_id: int,
        data: CashFlowProjectionEntryCreate,
    ):
        scenario = self.get_scenario(
            scenario_id
        )

        if scenario.estado != "ACTIVO":
            raise ConflictException(
                "El escenario no está activo."
            )

        entry = CashFlowProjectionEntry(
            escenario_id=scenario.id,
            fecha=data.fecha,
            tipo=data.tipo,
            categoria=(
                data.categoria or ""
            ).strip() or None,
            descripcion=data.descripcion.strip(),
            monto=round(float(data.monto), 2),
            probabilidad=float(
                data.probabilidad
            ),
            origen="MANUAL",
            referencia=(
                data.referencia or ""
            ).strip() or None,
        )

        self.db.add(entry)
        self.db.commit()
        return self.get_scenario(scenario.id)

    def delete_entry(
        self,
        scenario_id: int,
        entry_id: int,
    ):
        scenario = self.get_scenario(
            scenario_id
        )
        entry = self.db.get(
            CashFlowProjectionEntry,
            entry_id,
        )

        if (
            entry is None
            or entry.escenario_id
            != scenario.id
        ):
            raise NotFoundException(
                "Movimiento proyectado",
                entry_id,
            )

        self.db.delete(entry)
        self.db.commit()
        return self.get_scenario(scenario.id)

    def deactivate(self, scenario_id: int):
        scenario = self.get_scenario(
            scenario_id
        )
        scenario.estado = "INACTIVO"
        self.db.commit()
        return self.get_scenario(scenario.id)

    def project(
        self,
        scenario_id: int,
        *,
        days: int | None = None,
    ):
        scenario = self.get_scenario(
            scenario_id
        )
        horizon = (
            days
            if days is not None
            else scenario.horizonte_dias
        )
        start = datetime.utcnow().date()
        end = start + timedelta(days=horizon)

        daily: dict[str, dict] = {}

        def ensure_day(date_value):
            key = date_value.isoformat()

            if key not in daily:
                daily[key] = {
                    "fecha": key,
                    "ingresos": 0,
                    "egresos": 0,
                    "flujo_neto": 0,
                    "saldo_proyectado": 0,
                    "deficit": False,
                }

            return daily[key]

        for offset in range(horizon + 1):
            ensure_day(
                start + timedelta(days=offset)
            )

        for entry in scenario.movimientos:
            entry_date = entry.fecha.date()

            if not (
                start
                <= entry_date
                <= end
            ):
                continue

            weighted_amount = round(
                float(entry.monto)
                * float(entry.probabilidad)
                / 100,
                2,
            )
            row = ensure_day(entry_date)

            if entry.tipo == "INGRESO":
                row["ingresos"] += weighted_amount
            else:
                row["egresos"] += weighted_amount

        schedules = SupplierPaymentScheduleService(
            self.db
        ).list()

        for schedule in schedules:
            schedule_date = (
                schedule.fecha_programada.date()
            )

            if not (
                start
                <= schedule_date
                <= end
            ):
                continue

            if schedule.estado not in {
                "PENDIENTE_APROBACION",
                "APROBADA",
            }:
                continue

            ensure_day(
                schedule_date
            )["egresos"] += float(
                schedule.monto_programado
            )

        open_invoices = [
            invoice
            for invoice
            in AccountsPayableService(
                self.db
            ).list_invoices()
            if invoice.estado in {
                "PENDIENTE",
                "PARCIAL",
                "VENCIDA",
            }
        ]

        scheduled_by_invoice: dict[
            int,
            float,
        ] = {}

        for schedule in schedules:
            if schedule.estado in {
                "PENDIENTE_APROBACION",
                "APROBADA",
            }:
                scheduled_by_invoice[
                    schedule.factura_id
                ] = (
                    scheduled_by_invoice.get(
                        schedule.factura_id,
                        0,
                    )
                    + float(
                        schedule.monto_programado
                    )
                )

        for invoice in open_invoices:
            due_date = (
                invoice.fecha_vencimiento.date()
            )

            if not (
                start
                <= due_date
                <= end
            ):
                continue

            unscheduled = max(
                float(invoice.saldo or 0)
                - scheduled_by_invoice.get(
                    invoice.id,
                    0,
                ),
                0,
            )

            ensure_day(
                due_date
            )["egresos"] += unscheduled

        balance = float(
            scenario.saldo_inicial or 0
        )
        minimum_balance = balance
        deficit_days = 0
        first_deficit = None

        for key in sorted(daily):
            row = daily[key]
            row["ingresos"] = round(
                float(row["ingresos"]),
                2,
            )
            row["egresos"] = round(
                float(row["egresos"]),
                2,
            )
            row["flujo_neto"] = round(
                row["ingresos"]
                - row["egresos"],
                2,
            )
            balance = round(
                balance
                + row["flujo_neto"],
                2,
            )
            row["saldo_proyectado"] = (
                balance
            )
            row["deficit"] = balance < 0

            if balance < minimum_balance:
                minimum_balance = balance

            if row["deficit"]:
                deficit_days += 1

                if first_deficit is None:
                    first_deficit = key

        rows = [
            daily[key]
            for key in sorted(daily)
        ]
        total_income = sum(
            row["ingresos"]
            for row in rows
        )
        total_expense = sum(
            row["egresos"]
            for row in rows
        )

        return {
            "resumen": {
                "escenario_id": scenario.id,
                "escenario": scenario.nombre,
                "saldo_inicial": round(
                    float(
                        scenario.saldo_inicial
                    ),
                    2,
                ),
                "ingresos_proyectados": round(
                    total_income,
                    2,
                ),
                "egresos_proyectados": round(
                    total_expense,
                    2,
                ),
                "saldo_final_proyectado": (
                    round(balance, 2)
                ),
                "saldo_minimo_proyectado": (
                    round(
                        minimum_balance,
                        2,
                    )
                ),
                "dias_en_deficit": deficit_days,
                "primera_fecha_deficit": (
                    first_deficit
                ),
            },
            "flujo_diario": rows,
        }


class AccountingService:
    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _entry_options():
        return (
            selectinload(
                AccountingEntry.lineas
            ).selectinload(
                AccountingEntryLine.cuenta
            ),
        )

    def list_accounts(
        self,
        *,
        active_only: bool = True,
    ):
        stmt = select(AccountingAccount)

        if active_only:
            stmt = stmt.where(
                AccountingAccount.activa.is_(
                    True
                )
            )

        stmt = stmt.order_by(
            AccountingAccount.codigo.asc()
        )
        return list(
            self.db.scalars(stmt).all()
        )

    def create_account(
        self,
        data: AccountingAccountCreate,
    ):
        code = data.codigo.strip()

        existing = self.db.scalar(
            select(AccountingAccount).where(
                AccountingAccount.codigo
                == code
            )
        )

        if existing is not None:
            raise ConflictException(
                "Ya existe una cuenta "
                "con ese código."
            )

        if data.cuenta_padre_id:
            parent = self.db.get(
                AccountingAccount,
                data.cuenta_padre_id,
            )

            if parent is None:
                raise NotFoundException(
                    "Cuenta padre",
                    data.cuenta_padre_id,
                )

        account = AccountingAccount(
            codigo=code,
            nombre=data.nombre.strip(),
            tipo=data.tipo,
            naturaleza=data.naturaleza,
            cuenta_padre_id=(
                data.cuenta_padre_id
            ),
            permite_movimientos=(
                data.permite_movimientos
            ),
            activa=True,
        )

        self.db.add(account)
        self.db.commit()
        self.db.refresh(account)
        return account

    def _next_entry_number(self):
        last_id = self.db.scalar(
            select(
                sa.func.max(
                    AccountingEntry.id
                )
            )
        ) or 0

        return (
            f"AST-{last_id + 1:08d}"
        )

    def list_entries(
        self,
        *,
        status_value: str | None = None,
    ):
        stmt = select(
            AccountingEntry
        ).options(
            *self._entry_options()
        )

        if status_value:
            stmt = stmt.where(
                AccountingEntry.estado
                == status_value
            )

        stmt = stmt.order_by(
            AccountingEntry.fecha.desc(),
            AccountingEntry.id.desc(),
        )

        return list(
            self.db.scalars(
                stmt
            ).unique().all()
        )

    def get_entry(self, entry_id: int):
        stmt = (
            select(AccountingEntry)
            .options(
                *self._entry_options()
            )
            .where(
                AccountingEntry.id
                == entry_id
            )
        )
        entry = self.db.scalar(stmt)

        if entry is None:
            raise NotFoundException(
                "Asiento contable",
                entry_id,
            )

        return entry

    def create_entry(
        self,
        data: AccountingEntryCreate,
        current_user,
    ):
        total_debit = round(
            sum(
                float(line.debe)
                for line in data.lineas
            ),
            2,
        )
        total_credit = round(
            sum(
                float(line.haber)
                for line in data.lineas
            ),
            2,
        )

        if total_debit <= 0:
            raise ConflictException(
                "El asiento debe tener "
                "movimientos."
            )

        if abs(
            total_debit - total_credit
        ) > 0.009:
            raise ConflictException(
                "El asiento no está cuadrado."
            )

        entry = AccountingEntry(
            numero=self._next_entry_number(),
            fecha=data.fecha,
            glosa=data.glosa.strip(),
            referencia=(
                data.referencia or ""
            ).strip() or None,
            origen=data.origen.strip().upper(),
            estado="BORRADOR",
            creado_por_id=current_user.id,
        )

        self.db.add(entry)
        self.db.flush()

        for line_data in data.lineas:
            account = self.db.get(
                AccountingAccount,
                line_data.cuenta_id,
            )

            if account is None:
                raise NotFoundException(
                    "Cuenta contable",
                    line_data.cuenta_id,
                )

            if (
                not account.activa
                or not account
                .permite_movimientos
            ):
                raise ConflictException(
                    f"La cuenta "
                    f"{account.codigo} no admite "
                    "movimientos."
                )

            debit = round(
                float(line_data.debe),
                2,
            )
            credit = round(
                float(line_data.haber),
                2,
            )

            if (
                debit > 0
                and credit > 0
            ) or (
                debit <= 0
                and credit <= 0
            ):
                raise ConflictException(
                    "Cada línea debe registrar "
                    "solo Debe o solo Haber."
                )

            self.db.add(
                AccountingEntryLine(
                    asiento_id=entry.id,
                    cuenta_id=account.id,
                    descripcion=(
                        line_data.descripcion
                        or ""
                    ).strip() or None,
                    debe=debit,
                    haber=credit,
                    centro_costo=(
                        line_data.centro_costo
                        or ""
                    ).strip() or None,
                )
            )

        self.db.commit()
        return self.get_entry(entry.id)

    def post_entry(
        self,
        entry_id: int,
        current_user,
    ):
        entry = self.get_entry(entry_id)

        if entry.estado != "BORRADOR":
            raise ConflictException(
                "Solo un asiento en borrador "
                "puede contabilizarse."
            )

        total_debit = round(
            sum(
                float(line.debe)
                for line in entry.lineas
            ),
            2,
        )
        total_credit = round(
            sum(
                float(line.haber)
                for line in entry.lineas
            ),
            2,
        )

        if abs(
            total_debit - total_credit
        ) > 0.009:
            raise ConflictException(
                "El asiento no está cuadrado."
            )

        entry.estado = "CONTABILIZADO"
        entry.contabilizado_por_id = (
            current_user.id
        )
        entry.contabilizado_en = (
            datetime.utcnow()
        )

        self.db.commit()
        return self.get_entry(entry.id)

    def cancel_entry(self, entry_id: int):
        entry = self.get_entry(entry_id)

        if entry.estado == "CONTABILIZADO":
            raise ConflictException(
                "Un asiento contabilizado "
                "no puede anularse directamente."
            )

        entry.estado = "ANULADO"
        self.db.commit()
        return self.get_entry(entry.id)

    def trial_balance(
        self,
        date_from: datetime,
        date_to: datetime,
    ):
        rows = self.db.execute(
            select(
                AccountingAccount,
                sa.func.coalesce(
                    sa.func.sum(
                        AccountingEntryLine.debe
                    ),
                    0,
                ).label("debits"),
                sa.func.coalesce(
                    sa.func.sum(
                        AccountingEntryLine.haber
                    ),
                    0,
                ).label("credits"),
            )
            .join(
                AccountingEntryLine,
                AccountingEntryLine.cuenta_id
                == AccountingAccount.id,
            )
            .join(
                AccountingEntry,
                AccountingEntry.id
                == AccountingEntryLine.asiento_id,
            )
            .where(
                AccountingEntry.estado
                == "CONTABILIZADO",
                AccountingEntry.fecha
                >= date_from,
                AccountingEntry.fecha
                <= date_to,
            )
            .group_by(
                AccountingAccount.id
            )
            .order_by(
                AccountingAccount.codigo.asc()
            )
        ).all()

        accounts = []
        total_debits = 0.0
        total_credits = 0.0

        for account, debits, credits in rows:
            debit_value = float(
                debits or 0
            )
            credit_value = float(
                credits or 0
            )
            balance = (
                debit_value - credit_value
            )
            total_debits += debit_value
            total_credits += credit_value

            accounts.append(
                {
                    "cuenta_id": account.id,
                    "codigo": account.codigo,
                    "nombre": account.nombre,
                    "tipo": account.tipo,
                    "debitos": round(
                        debit_value,
                        2,
                    ),
                    "creditos": round(
                        credit_value,
                        2,
                    ),
                    "saldo_deudor": round(
                        max(balance, 0),
                        2,
                    ),
                    "saldo_acreedor": round(
                        max(-balance, 0),
                        2,
                    ),
                }
            )

        difference = round(
            total_debits - total_credits,
            2,
        )

        return {
            "resumen": {
                "fecha_desde": (
                    date_from.date().isoformat()
                ),
                "fecha_hasta": (
                    date_to.date().isoformat()
                ),
                "total_debitos": round(
                    total_debits,
                    2,
                ),
                "total_creditos": round(
                    total_credits,
                    2,
                ),
                "diferencia": difference,
                "cuadrado": (
                    abs(difference) <= 0.009
                ),
            },
            "cuentas": accounts,
        }

    def ledger(
        self,
        account_id: int,
        date_from: datetime,
        date_to: datetime,
    ):
        account = self.db.get(
            AccountingAccount,
            account_id,
        )

        if account is None:
            raise NotFoundException(
                "Cuenta contable",
                account_id,
            )

        rows = self.db.execute(
            select(
                AccountingEntry,
                AccountingEntryLine,
            )
            .join(
                AccountingEntryLine,
                AccountingEntryLine.asiento_id
                == AccountingEntry.id,
            )
            .where(
                AccountingEntry.estado
                == "CONTABILIZADO",
                AccountingEntryLine.cuenta_id
                == account_id,
                AccountingEntry.fecha
                >= date_from,
                AccountingEntry.fecha
                <= date_to,
            )
            .order_by(
                AccountingEntry.fecha.asc(),
                AccountingEntry.id.asc(),
            )
        ).all()

        result = []
        balance = 0.0

        for entry, line in rows:
            balance = round(
                balance
                + float(line.debe)
                - float(line.haber),
                2,
            )

            result.append(
                {
                    "fecha": entry.fecha,
                    "asiento_numero": (
                        entry.numero
                    ),
                    "glosa": (
                        line.descripcion
                        or entry.glosa
                    ),
                    "debe": float(line.debe),
                    "haber": float(line.haber),
                    "saldo": balance,
                }
            )

        return result
