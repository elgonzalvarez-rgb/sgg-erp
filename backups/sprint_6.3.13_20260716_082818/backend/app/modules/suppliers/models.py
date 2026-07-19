"""Modelos públicos del dominio. Conservan identidad ORM."""

from app.modules.purchasing.models import (
    Supplier,
    SupplierPart,
)

__all__ = ['Supplier', 'SupplierPart']
