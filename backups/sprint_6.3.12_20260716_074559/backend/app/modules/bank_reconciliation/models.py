"""Modelos públicos del dominio. Conservan identidad ORM."""

from app.modules.purchasing.models import (
    BankTransaction,
)

__all__ = ['BankTransaction']
