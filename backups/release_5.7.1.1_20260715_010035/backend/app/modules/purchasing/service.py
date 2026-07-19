from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import ConflictException, NotFoundException
from app.models.repuesto import Repuesto
from app.modules.purchasing.models import Supplier, SupplierPart
from app.modules.purchasing.schemas import (
    SupplierCreate,
    SupplierPartCreate,
    SupplierUpdate,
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
