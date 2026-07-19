"""Interfaz pública estable del dominio accounts_payable."""

from app.modules.accounts_payable.api import (
    ROUTE_PREFIXES,
    owns_path,
    router,
)

__all__ = [
    "ROUTE_PREFIXES",
    "owns_path",
    "router",
]
