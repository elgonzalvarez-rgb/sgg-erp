"""Punto de entrada estable para la API financiera."""

from app.modules.purchasing.api import (
    router as finance_router,
)


router = finance_router

__all__ = [
    "finance_router",
    "router",
]
