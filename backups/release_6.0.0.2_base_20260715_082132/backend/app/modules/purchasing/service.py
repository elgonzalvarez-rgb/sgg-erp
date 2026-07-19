import sqlalchemy as sa
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import ConflictException, NotFoundException
from app.models.repuesto import Repuesto
from app.modules.purchasing.models import (
    PurchaseOrder,
    PurchaseOrderItem,
    Supplier,
    SupplierPart,
)
from app.modules.purchasing.schemas import (
    SupplierCreate,
    SupplierPartCreate,
    SupplierUpdate,
    PurchaseOrderCreate,
    PurchaseOrderUpdate,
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
