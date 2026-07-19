"""Interfaz pública estable del dominio accounting."""

from app.modules.accounting.api import (
    ROUTE_PREFIXES,
    owns_path,
    router,
)

__all__ = [
    "ROUTE_PREFIXES",
    "owns_path",
    "router",
]
