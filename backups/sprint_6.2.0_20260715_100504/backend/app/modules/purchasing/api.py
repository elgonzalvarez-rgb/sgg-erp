from io import BytesIO

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.usuario import Usuario
from app.pdf.orden_compra_pdf import (
    build_purchase_order_pdf,
    build_purchase_receipt_pdf,
)
from app.modules.purchasing.schemas import (
    SupplierCreate,
    SupplierPartCreate,
    SupplierPartRead,
    SupplierRead,
    SupplierUpdate,
    PurchaseOrderCreate,
    PurchaseOrderRead,
    PurchaseOrderUpdate,
    PurchaseReceiptCreate,
    PurchaseReceiptRead,
    PurchaseOrderEmailSend,
    PurchaseOrderEmailRead,
    PurchasingDashboardRead,
    ReplenishmentSuggestionRead,
)
from app.modules.purchasing.service import (
    PurchaseOrderService,
    PurchasingDashboardService,
    SupplierService,
)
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


@router.get(
    "/purchase-orders",
    response_model=list[PurchaseOrderRead],
)
def list_purchase_orders(
    estado: str | None = Query(default=None, max_length=30),
    proveedor_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("inventory.view")),
):
    return PurchaseOrderService(db).list_orders(
        estado=estado,
        proveedor_id=proveedor_id,
    )


@router.get(
    "/purchase-orders/{order_id}",
    response_model=PurchaseOrderRead,
)
def get_purchase_order(
    order_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("inventory.view")),
):
    return PurchaseOrderService(db).get(order_id)


@router.post(
    "/purchase-orders",
    response_model=PurchaseOrderRead,
    status_code=status.HTTP_201_CREATED,
)
def create_purchase_order(
    data: PurchaseOrderCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return PurchaseOrderService(db).create(data, current_user)


@router.put(
    "/purchase-orders/{order_id}",
    response_model=PurchaseOrderRead,
)
def update_purchase_order(
    order_id: int,
    data: PurchaseOrderUpdate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("inventory.update")),
):
    return PurchaseOrderService(db).update(order_id, data)


@router.post(
    "/purchase-orders/{order_id}/send",
    response_model=PurchaseOrderRead,
)
def send_purchase_order(
    order_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("inventory.update")),
):
    return PurchaseOrderService(db).change_status(order_id, "ENVIADA")


@router.post(
    "/purchase-orders/{order_id}/approve",
    response_model=PurchaseOrderRead,
)
def approve_purchase_order(
    order_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("inventory.update")),
):
    return PurchaseOrderService(db).change_status(order_id, "APROBADA")


@router.post(
    "/purchase-orders/{order_id}/cancel",
    response_model=PurchaseOrderRead,
)
def cancel_purchase_order(
    order_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("inventory.update")),
):
    return PurchaseOrderService(db).change_status(order_id, "ANULADA")


@router.get(
    "/purchase-orders/{order_id}/receipts",
    response_model=list[PurchaseReceiptRead],
)
def list_purchase_receipts(
    order_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return PurchaseOrderService(db).list_receipts(
        order_id,
    )


@router.post(
    "/purchase-orders/{order_id}/receipts",
    response_model=PurchaseReceiptRead,
    status_code=status.HTTP_201_CREATED,
)
def receive_purchase_order(
    order_id: int,
    data: PurchaseReceiptCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return PurchaseOrderService(db).receive(
        order_id,
        data,
        current_user,
    )


@router.get(
    "/purchase-orders/{order_id}/pdf",
)
def purchase_order_pdf(
    order_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    order = PurchaseOrderService(db).get(
        order_id
    )
    content = build_purchase_order_pdf(
        order
    )

    return StreamingResponse(
        BytesIO(content),
        media_type="application/pdf",
        headers={
            "Content-Disposition": (
                "attachment; "
                f'filename="{order.numero}.pdf"'
            ),
        },
    )


@router.get(
    "/purchase-orders/{order_id}"
    "/receipts/{receipt_id}/pdf",
)
def purchase_receipt_pdf(
    order_id: int,
    receipt_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    service = PurchaseOrderService(db)
    order = service.get(order_id)
    receipt = service.get_receipt(
        order_id,
        receipt_id,
    )
    content = build_purchase_receipt_pdf(
        receipt,
        order,
    )

    return StreamingResponse(
        BytesIO(content),
        media_type="application/pdf",
        headers={
            "Content-Disposition": (
                "attachment; "
                f'filename="{receipt.numero}.pdf"'
            ),
        },
    )


@router.get(
    "/purchase-orders/{order_id}/email-history",
    response_model=list[PurchaseOrderEmailRead],
)
def purchase_order_email_history(
    order_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return PurchaseOrderService(db).email_history(
        order_id
    )


@router.post(
    "/purchase-orders/{order_id}/email",
    response_model=PurchaseOrderEmailRead,
    status_code=status.HTTP_201_CREATED,
)
def email_purchase_order(
    order_id: int,
    data: PurchaseOrderEmailSend,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return PurchaseOrderService(db).send_email(
        order_id,
        data,
        current_user,
    )


@router.get(
    "/dashboard",
    response_model=PurchasingDashboardRead,
)
def purchasing_dashboard(
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return PurchasingDashboardService(db).dashboard()


@router.get(
    "/replenishment-suggestions",
    response_model=list[ReplenishmentSuggestionRead],
)
def replenishment_suggestions(
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return PurchasingDashboardService(
        db
    ).replenishment_suggestions(limit=limit)
