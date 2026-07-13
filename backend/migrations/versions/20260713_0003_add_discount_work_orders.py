"""Agregar descuento a órdenes de trabajo.

Revision ID: 20260713_0003
Revises: 20260713_0002
Create Date: 2026-07-13
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "20260713_0003"
down_revision: str | None = "20260713_0002"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """
    Agrega la columna descuento a ordenes_trabajo.

    El valor por defecto permite actualizar correctamente
    las órdenes de trabajo que ya existen.
    """
    op.add_column(
        "ordenes_trabajo",
        sa.Column(
            "descuento",
            sa.Float(),
            nullable=False,
            server_default=sa.text("0"),
        ),
    )


def downgrade() -> None:
    """Elimina la columna descuento."""
    op.drop_column(
        "ordenes_trabajo",
        "descuento",
    )