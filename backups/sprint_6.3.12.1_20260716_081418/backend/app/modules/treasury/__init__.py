"""Interfaz pública estable del dominio treasury."""

from app.modules.treasury.api import (
    ROUTE_PREFIXES,
    owns_path,
    router,
)

__all__ = [
    "ROUTE_PREFIXES",
    "owns_path",
    "router",
]
