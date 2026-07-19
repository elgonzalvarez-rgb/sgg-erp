"""Catálogo de rutas públicas del dominio."""

from app.modules.purchasing.api import (
    router as legacy_router,
)


ROUTE_PREFIXES = ['/purchasing/purchase-orders', '/purchasing/purchase-requisitions', '/purchasing/dashboard', '/purchasing/replenishment-suggestions']


def owns_path(path: str) -> bool:
    return any(
        path.startswith(prefix)
        for prefix in ROUTE_PREFIXES
    )


router = legacy_router

__all__ = [
    "ROUTE_PREFIXES",
    "owns_path",
    "router",
]
