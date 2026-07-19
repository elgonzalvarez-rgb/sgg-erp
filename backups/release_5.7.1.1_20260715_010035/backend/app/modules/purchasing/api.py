from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.purchasing.schemas import (
    SupplierCreate,
    SupplierPartCreate,
    SupplierPartRead,
    SupplierRead,
    SupplierUpdate,
)
from app.modules.purchasing.service import SupplierService
from app.modules.security.dependencies import require_permissions


router = APIRouter(
    prefix="/purchasing",
    tags=["Compras y Proveedores 5.7"],
)


@router.get("/suppliers", response_model=list[SupplierRead])
def list_suppliers(
    query: str | None = Query(default=None, max_length=200),
    active_only: bool = False,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("inventory.view")),
):
    return SupplierService(db).list(
        query=query,
        active_only=active_only,
    )


@router.get("/suppliers/{supplier_id}", response_model=SupplierRead)
def get_supplier(
    supplier_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("inventory.view")),
):
    return SupplierService(db).get(supplier_id)


@router.post(
    "/suppliers",
    response_model=SupplierRead,
    status_code=status.HTTP_201_CREATED,
)
def create_supplier(
    data: SupplierCreate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("inventory.update")),
):
    return SupplierService(db).create(data)


@router.put(
    "/suppliers/{supplier_id}",
    response_model=SupplierRead,
)
def update_supplier(
    supplier_id: int,
    data: SupplierUpdate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("inventory.update")),
):
    return SupplierService(db).update(supplier_id, data)


@router.delete("/suppliers/{supplier_id}")
def deactivate_supplier(
    supplier_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("inventory.update")),
):
    return SupplierService(db).deactivate(supplier_id)


@router.get(
    "/suppliers/{supplier_id}/catalog",
    response_model=list[SupplierPartRead],
)
def supplier_catalog(
    supplier_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("inventory.view")),
):
    return SupplierService(db).catalog(supplier_id)


@router.post(
    "/suppliers/{supplier_id}/catalog",
    response_model=SupplierPartRead,
)
def upsert_supplier_catalog(
    supplier_id: int,
    data: SupplierPartCreate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("inventory.update")),
):
    return SupplierService(db).upsert_catalog_item(
        supplier_id,
        data,
    )


@router.delete(
    "/suppliers/{supplier_id}/catalog/{item_id}",
)
def remove_supplier_catalog_item(
    supplier_id: int,
    item_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("inventory.update")),
):
    return SupplierService(db).remove_catalog_item(
        supplier_id,
        item_id,
    )
