"""Servicios públicos del dominio.

La implementación permanece temporalmente en purchasing para compatibilidad.
"""

from app.modules.purchasing.service import (
    CashFlowProjectionService,
)

__all__ = ['CashFlowProjectionService']
