"""Agregar columnas de auditoría a órdenes de trabajo.

Revision ID: 20260713_0004
Revises: 20260713_0003
Create Date: 2026-07-13
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "20260713_0004"
down_revision: str | None = "20260713_0003"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """Agrega created_at y updated_at a ordenes_trabajo."""

    op.add_column(
        "ordenes_trabajo",
        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
    )

    op.add_column(
        "ordenes_trabajo",
        sa.Column(
            "updated_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
    )


def downgrade() -> None:
    """Elimina las columnas de auditoría."""

    op.drop_column(
        "ordenes_trabajo",
        "updated_at",
    )

    op.drop_column(
        "ordenes_trabajo",
        "created_at",
    )