"""Interfaz pública estable del dominio bank_reconciliation."""

from app.modules.bank_reconciliation.api import (
    ROUTE_PREFIXES,
    owns_path,
    router,
)

__all__ = [
    "ROUTE_PREFIXES",
    "owns_path",
    "router",
]
