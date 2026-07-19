"""Interfaz pública estable del dominio purchase_orders."""

from app.modules.purchase_orders.api import (
    ROUTE_PREFIXES,
    owns_path,
    router,
)

__all__ = [
    "ROUTE_PREFIXES",
    "owns_path",
    "router",
]
