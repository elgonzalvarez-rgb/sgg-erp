"""Interfaz pública estable del dominio budgeting."""

from app.modules.budgeting.api import (
    ROUTE_PREFIXES,
    owns_path,
    router,
)

__all__ = [
    "ROUTE_PREFIXES",
    "owns_path",
    "router",
]
