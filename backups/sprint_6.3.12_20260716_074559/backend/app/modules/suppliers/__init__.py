"""Interfaz pública estable del dominio suppliers."""

from app.modules.suppliers.api import (
    ROUTE_PREFIXES,
    owns_path,
    router,
)

__all__ = [
    "ROUTE_PREFIXES",
    "owns_path",
    "router",
]
