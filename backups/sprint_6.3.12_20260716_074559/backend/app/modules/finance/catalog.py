from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FinanceDomain:
    name: str
    route_prefixes: tuple[str, ...]


FINANCE_DOMAINS = (
    FinanceDomain(
        "suppliers",
        ("/purchasing/suppliers",),
    ),
    FinanceDomain(
        "purchase_orders",
        (
            "/purchasing/purchase-orders",
            "/purchasing/purchase-requisitions",
            "/purchasing/dashboard",
            "/purchasing/replenishment-suggestions",
        ),
    ),
    FinanceDomain(
        "accounts_payable",
        ("/purchasing/accounts-payable",),
    ),
    FinanceDomain(
        "treasury",
        ("/purchasing/treasury",),
    ),
    FinanceDomain(
        "bank_reconciliation",
        ("/purchasing/bank-reconciliation",),
    ),
    FinanceDomain(
        "budgeting",
        ("/purchasing/budgets",),
    ),
    FinanceDomain(
        "cash_flow",
        ("/purchasing/cash-flow",),
    ),
    FinanceDomain(
        "accounting",
        ("/purchasing/accounting",),
    ),
    FinanceDomain(
        "reports",
        ("/purchasing/reports",),
    ),
)


def domain_for_path(path: str) -> str | None:
    for domain in FINANCE_DOMAINS:
        if any(
            path.startswith(prefix)
            for prefix in domain.route_prefixes
        ):
            return domain.name

    return None
