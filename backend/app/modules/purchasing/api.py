from datetime import datetime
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
    PurchaseRequisitionCreate,
    PurchaseRequisitionUpdate,
    PurchaseRequisitionReject,
    PurchaseRequisitionConvert,
    PurchaseRequisitionRead,
    SupplierInvoiceCreate,
    SupplierInvoiceUpdate,
    SupplierInvoiceRead,
    SupplierPaymentCreate,
    AccountsPayableDashboardRead,
    ThreeWayMatchRead,
    ThreeWayMatchSummary,
    SupplierPaymentScheduleCreate,
    SupplierPaymentScheduleReject,
    SupplierPaymentScheduleRead,
    PaymentScheduleDashboardRead,
    TreasuryDashboardRead,
    BankTransactionCreate,
    BankTransactionMatch,
    BankTransactionRead,
    BankReconciliationCandidateRead,
    BankReconciliationDashboardRead,
    MonthlyPurchasingReportRead,
    PurchasingBudgetCreate,
    PurchasingBudgetUpdate,
    PurchasingBudgetRead,
    BudgetControlDashboardRead,
    CashFlowScenarioCreate,
    CashFlowScenarioRead,
    CashFlowProjectionEntryCreate,
    CashFlowProjectionRead,
    AccountingAccountCreate,
    AccountingAccountRead,
    AccountingEntryCreate,
    AccountingEntryRead,
    TrialBalanceRead,
    GeneralLedgerLineRead,
)
from app.modules.purchasing.service import (
    PurchaseOrderService,
    PurchasingDashboardService,
    PurchaseRequisitionService,
    AccountsPayableService,
    ThreeWayMatchService,
    SupplierPaymentScheduleService,
    TreasuryService,
    BankReconciliationService,
    PurchasingReportsService,
    PurchasingBudgetService,
    CashFlowProjectionService,
    AccountingService,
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


@router.get(
    "/purchase-requisitions",
    response_model=list[PurchaseRequisitionRead],
)
def list_purchase_requisitions(
    estado: str | None = Query(default=None, max_length=30),
    prioridad: str | None = Query(default=None, max_length=20),
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return PurchaseRequisitionService(db).list(
        estado=estado,
        prioridad=prioridad,
    )


@router.get(
    "/purchase-requisitions/{requisition_id}",
    response_model=PurchaseRequisitionRead,
)
def get_purchase_requisition(
    requisition_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return PurchaseRequisitionService(db).get(
        requisition_id
    )


@router.post(
    "/purchase-requisitions",
    response_model=PurchaseRequisitionRead,
    status_code=status.HTTP_201_CREATED,
)
def create_purchase_requisition(
    data: PurchaseRequisitionCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return PurchaseRequisitionService(db).create(
        data,
        current_user,
    )


@router.put(
    "/purchase-requisitions/{requisition_id}",
    response_model=PurchaseRequisitionRead,
)
def update_purchase_requisition(
    requisition_id: int,
    data: PurchaseRequisitionUpdate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return PurchaseRequisitionService(db).update(
        requisition_id,
        data,
    )


@router.post(
    "/purchase-requisitions/{requisition_id}/submit",
    response_model=PurchaseRequisitionRead,
)
def submit_purchase_requisition(
    requisition_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return PurchaseRequisitionService(db).submit(
        requisition_id,
        current_user,
    )


@router.post(
    "/purchase-requisitions/{requisition_id}/approve",
    response_model=PurchaseRequisitionRead,
)
def approve_purchase_requisition(
    requisition_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return PurchaseRequisitionService(db).approve(
        requisition_id,
        current_user,
    )


@router.post(
    "/purchase-requisitions/{requisition_id}/reject",
    response_model=PurchaseRequisitionRead,
)
def reject_purchase_requisition(
    requisition_id: int,
    data: PurchaseRequisitionReject,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return PurchaseRequisitionService(db).reject(
        requisition_id,
        data.motivo,
        current_user,
    )


@router.post(
    "/purchase-requisitions/{requisition_id}/convert",
    response_model=PurchaseRequisitionRead,
)
def convert_purchase_requisition(
    requisition_id: int,
    data: PurchaseRequisitionConvert,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return PurchaseRequisitionService(db).convert(
        requisition_id,
        data,
        current_user,
    )


@router.post(
    "/purchase-requisitions/{requisition_id}/cancel",
    response_model=PurchaseRequisitionRead,
)
def cancel_purchase_requisition(
    requisition_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return PurchaseRequisitionService(db).cancel(
        requisition_id,
        current_user,
    )


@router.get(
    "/accounts-payable/invoices",
    response_model=list[SupplierInvoiceRead],
)
def list_supplier_invoices(
    estado: str | None = Query(
        default=None,
        max_length=30,
    ),
    proveedor_id: int | None = Query(
        default=None,
        gt=0,
    ),
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return AccountsPayableService(
        db
    ).list_invoices(
        estado=estado,
        proveedor_id=proveedor_id,
    )


@router.get(
    "/accounts-payable/invoices/{invoice_id}",
    response_model=SupplierInvoiceRead,
)
def get_supplier_invoice(
    invoice_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return AccountsPayableService(
        db
    ).get_invoice(invoice_id)


@router.post(
    "/accounts-payable/invoices",
    response_model=SupplierInvoiceRead,
    status_code=status.HTTP_201_CREATED,
)
def create_supplier_invoice(
    data: SupplierInvoiceCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return AccountsPayableService(
        db
    ).create_invoice(
        data,
        current_user,
    )


@router.put(
    "/accounts-payable/invoices/{invoice_id}",
    response_model=SupplierInvoiceRead,
)
def update_supplier_invoice(
    invoice_id: int,
    data: SupplierInvoiceUpdate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return AccountsPayableService(
        db
    ).update_invoice(
        invoice_id,
        data,
    )


@router.post(
    "/accounts-payable/invoices/{invoice_id}/payments",
    response_model=SupplierInvoiceRead,
    status_code=status.HTTP_201_CREATED,
)
def register_supplier_payment(
    invoice_id: int,
    data: SupplierPaymentCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return AccountsPayableService(
        db
    ).register_payment(
        invoice_id,
        data,
        current_user,
    )


@router.post(
    "/accounts-payable/invoices/{invoice_id}/cancel",
    response_model=SupplierInvoiceRead,
)
def cancel_supplier_invoice(
    invoice_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return AccountsPayableService(
        db
    ).cancel_invoice(invoice_id)


@router.get(
    "/accounts-payable/dashboard",
    response_model=AccountsPayableDashboardRead,
)
def accounts_payable_dashboard(
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return AccountsPayableService(db).dashboard()


@router.get(
    "/accounts-payable/invoices/{invoice_id}/three-way-match",
    response_model=ThreeWayMatchRead,
)
def get_three_way_match(
    invoice_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return ThreeWayMatchService(
        db
    ).match_invoice(invoice_id)


@router.get(
    "/accounts-payable/three-way-match",
    response_model=ThreeWayMatchSummary,
)
def get_three_way_match_summary(
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return ThreeWayMatchService(db).summary()


@router.get(
    "/accounts-payable/payment-schedules",
    response_model=list[SupplierPaymentScheduleRead],
)
def list_payment_schedules(
    estado: str | None = Query(
        default=None,
        max_length=30,
    ),
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return SupplierPaymentScheduleService(
        db
    ).list(estado=estado)


@router.get(
    "/accounts-payable/payment-schedules/{schedule_id}",
    response_model=SupplierPaymentScheduleRead,
)
def get_payment_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return SupplierPaymentScheduleService(
        db
    ).get(schedule_id)


@router.post(
    "/accounts-payable/payment-schedules",
    response_model=SupplierPaymentScheduleRead,
    status_code=status.HTTP_201_CREATED,
)
def create_payment_schedule(
    data: SupplierPaymentScheduleCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return SupplierPaymentScheduleService(
        db
    ).create(data, current_user)


@router.post(
    "/accounts-payable/payment-schedules/{schedule_id}/approve",
    response_model=SupplierPaymentScheduleRead,
)
def approve_payment_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return SupplierPaymentScheduleService(
        db
    ).approve(schedule_id, current_user)


@router.post(
    "/accounts-payable/payment-schedules/{schedule_id}/reject",
    response_model=SupplierPaymentScheduleRead,
)
def reject_payment_schedule(
    schedule_id: int,
    data: SupplierPaymentScheduleReject,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return SupplierPaymentScheduleService(
        db
    ).reject(
        schedule_id,
        data.motivo,
        current_user,
    )


@router.post(
    "/accounts-payable/payment-schedules/{schedule_id}/execute",
    response_model=SupplierPaymentScheduleRead,
)
def execute_payment_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return SupplierPaymentScheduleService(
        db
    ).execute(schedule_id, current_user)


@router.post(
    "/accounts-payable/payment-schedules/{schedule_id}/cancel",
    response_model=SupplierPaymentScheduleRead,
)
def cancel_payment_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return SupplierPaymentScheduleService(
        db
    ).cancel(schedule_id)


@router.get(
    "/accounts-payable/payment-schedules-dashboard",
    response_model=PaymentScheduleDashboardRead,
)
def payment_schedules_dashboard(
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return SupplierPaymentScheduleService(
        db
    ).dashboard()


@router.get(
    "/treasury/dashboard",
    response_model=TreasuryDashboardRead,
)
def treasury_dashboard(
    days: int = Query(default=30, ge=7, le=90),
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return TreasuryService(
        db
    ).dashboard(days=days)


@router.get(
    "/bank-reconciliation/transactions",
    response_model=list[BankTransactionRead],
)
def list_bank_transactions(
    estado: str | None = Query(
        default=None,
        max_length=30,
    ),
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return BankReconciliationService(
        db
    ).list_transactions(estado=estado)


@router.post(
    "/bank-reconciliation/transactions",
    response_model=BankTransactionRead,
    status_code=status.HTTP_201_CREATED,
)
def create_bank_transaction(
    data: BankTransactionCreate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return BankReconciliationService(
        db
    ).create_transaction(data)


@router.get(
    "/bank-reconciliation/transactions/{transaction_id}/candidates",
    response_model=list[
        BankReconciliationCandidateRead
    ],
)
def bank_transaction_candidates(
    transaction_id: int,
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return BankReconciliationService(
        db
    ).candidates(
        transaction_id,
        limit=limit,
    )


@router.post(
    "/bank-reconciliation/transactions/{transaction_id}/match",
    response_model=BankTransactionRead,
)
def reconcile_bank_transaction(
    transaction_id: int,
    data: BankTransactionMatch,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return BankReconciliationService(
        db
    ).reconcile(
        transaction_id,
        data.pago_proveedor_id,
        current_user,
    )


@router.post(
    "/bank-reconciliation/transactions/{transaction_id}/unmatch",
    response_model=BankTransactionRead,
)
def unmatch_bank_transaction(
    transaction_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return BankReconciliationService(
        db
    ).unmatch(transaction_id)


@router.get(
    "/bank-reconciliation/dashboard",
    response_model=BankReconciliationDashboardRead,
)
def bank_reconciliation_dashboard(
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return BankReconciliationService(
        db
    ).dashboard()


@router.get(
    "/reports/monthly",
    response_model=MonthlyPurchasingReportRead,
)
def monthly_purchasing_report(
    period: str = Query(
        ...,
        min_length=7,
        max_length=7,
    ),
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return PurchasingReportsService(
        db
    ).monthly(period)


@router.get(
    "/budgets",
    response_model=list[PurchasingBudgetRead],
)
def list_purchasing_budgets(
    year: int | None = Query(
        default=None,
        ge=2020,
        le=2100,
    ),
    month: int | None = Query(
        default=None,
        ge=1,
        le=12,
    ),
    active_only: bool = Query(default=False),
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return PurchasingBudgetService(
        db
    ).list(
        year=year,
        month=month,
        active_only=active_only,
    )


@router.post(
    "/budgets",
    response_model=PurchasingBudgetRead,
    status_code=status.HTTP_201_CREATED,
)
def create_purchasing_budget(
    data: PurchasingBudgetCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return PurchasingBudgetService(
        db
    ).create(data, current_user)


@router.put(
    "/budgets/{budget_id}",
    response_model=PurchasingBudgetRead,
)
def update_purchasing_budget(
    budget_id: int,
    data: PurchasingBudgetUpdate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return PurchasingBudgetService(
        db
    ).update(budget_id, data)


@router.post(
    "/budgets/{budget_id}/deactivate",
    response_model=PurchasingBudgetRead,
)
def deactivate_purchasing_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return PurchasingBudgetService(
        db
    ).deactivate(budget_id)


@router.get(
    "/budgets/dashboard",
    response_model=BudgetControlDashboardRead,
)
def purchasing_budget_dashboard(
    year: int = Query(ge=2020, le=2100),
    month: int = Query(ge=1, le=12),
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return PurchasingBudgetService(
        db
    ).dashboard(year, month)


@router.get(
    "/cash-flow/scenarios",
    response_model=list[CashFlowScenarioRead],
)
def list_cash_flow_scenarios(
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return CashFlowProjectionService(
        db
    ).list_scenarios()


@router.post(
    "/cash-flow/scenarios",
    response_model=CashFlowScenarioRead,
    status_code=status.HTTP_201_CREATED,
)
def create_cash_flow_scenario(
    data: CashFlowScenarioCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return CashFlowProjectionService(
        db
    ).create_scenario(
        data,
        current_user,
    )


@router.post(
    "/cash-flow/scenarios/{scenario_id}/entries",
    response_model=CashFlowScenarioRead,
    status_code=status.HTTP_201_CREATED,
)
def add_cash_flow_entry(
    scenario_id: int,
    data: CashFlowProjectionEntryCreate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return CashFlowProjectionService(
        db
    ).add_entry(
        scenario_id,
        data,
    )


@router.delete(
    "/cash-flow/scenarios/{scenario_id}/entries/{entry_id}",
    response_model=CashFlowScenarioRead,
)
def delete_cash_flow_entry(
    scenario_id: int,
    entry_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return CashFlowProjectionService(
        db
    ).delete_entry(
        scenario_id,
        entry_id,
    )


@router.post(
    "/cash-flow/scenarios/{scenario_id}/deactivate",
    response_model=CashFlowScenarioRead,
)
def deactivate_cash_flow_scenario(
    scenario_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.update")
    ),
):
    return CashFlowProjectionService(
        db
    ).deactivate(scenario_id)


@router.get(
    "/cash-flow/scenarios/{scenario_id}/projection",
    response_model=CashFlowProjectionRead,
)
def cash_flow_projection(
    scenario_id: int,
    days: int | None = Query(
        default=None,
        ge=7,
        le=365,
    ),
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions("inventory.view")
    ),
):
    return CashFlowProjectionService(
        db
    ).project(
        scenario_id,
        days=days,
    )


@router.get(
    "/accounting/accounts",
    response_model=list[
        AccountingAccountRead
    ],
)
def list_accounting_accounts(
    active_only: bool = Query(
        default=True
    ),
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions(
            "inventory.view"
        )
    ),
):
    return AccountingService(
        db
    ).list_accounts(
        active_only=active_only
    )


@router.post(
    "/accounting/accounts",
    response_model=AccountingAccountRead,
    status_code=status.HTTP_201_CREATED,
)
def create_accounting_account(
    data: AccountingAccountCreate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions(
            "inventory.update"
        )
    ),
):
    return AccountingService(
        db
    ).create_account(data)


@router.get(
    "/accounting/entries",
    response_model=list[
        AccountingEntryRead
    ],
)
def list_accounting_entries(
    estado: str | None = Query(
        default=None,
        max_length=20,
    ),
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions(
            "inventory.view"
        )
    ),
):
    return AccountingService(
        db
    ).list_entries(
        status_value=estado
    )


@router.post(
    "/accounting/entries",
    response_model=AccountingEntryRead,
    status_code=status.HTTP_201_CREATED,
)
def create_accounting_entry(
    data: AccountingEntryCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions(
            "inventory.update"
        )
    ),
):
    return AccountingService(
        db
    ).create_entry(
        data,
        current_user,
    )


@router.post(
    "/accounting/entries/{entry_id}/post",
    response_model=AccountingEntryRead,
)
def post_accounting_entry(
    entry_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions(
            "inventory.update"
        )
    ),
):
    return AccountingService(
        db
    ).post_entry(
        entry_id,
        current_user,
    )


@router.post(
    "/accounting/entries/{entry_id}/cancel",
    response_model=AccountingEntryRead,
)
def cancel_accounting_entry(
    entry_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions(
            "inventory.update"
        )
    ),
):
    return AccountingService(
        db
    ).cancel_entry(entry_id)


@router.get(
    "/accounting/trial-balance",
    response_model=TrialBalanceRead,
)
def accounting_trial_balance(
    date_from: datetime = Query(...),
    date_to: datetime = Query(...),
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions(
            "inventory.view"
        )
    ),
):
    return AccountingService(
        db
    ).trial_balance(
        date_from,
        date_to,
    )


@router.get(
    "/accounting/ledger/{account_id}",
    response_model=list[
        GeneralLedgerLineRead
    ],
)
def accounting_ledger(
    account_id: int,
    date_from: datetime = Query(...),
    date_to: datetime = Query(...),
    db: Session = Depends(get_db),
    _: Usuario = Depends(
        require_permissions(
            "inventory.view"
        )
    ),
):
    return AccountingService(
        db
    ).ledger(
        account_id,
        date_from,
        date_to,
    )
