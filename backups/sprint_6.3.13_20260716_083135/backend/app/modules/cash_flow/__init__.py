"""Interfaz pública estable del dominio cash_flow."""

from app.modules.cash_flow.api import (
    ROUTE_PREFIXES,
    owns_path,
    router,
)

__all__ = [
    "ROUTE_PREFIXES",
    "owns_path",
    "router",
]
