"""Mapa de compatibilidad durante la extracción por dominios."""

DOMAIN_IMPORTS = {
    "SupplierService": "app.modules.suppliers.service",
    "PurchaseOrderService": "app.modules.purchase_orders.service",
    "AccountsPayableService": "app.modules.accounts_payable.service",
    "TreasuryService": "app.modules.treasury.service",
    "BankReconciliationService": (
        "app.modules.bank_reconciliation.service"
    ),
    "PurchasingBudgetService": "app.modules.budgeting.service",
    "CashFlowProjectionService": "app.modules.cash_flow.service",
    "AccountingService": "app.modules.accounting.service",
}
