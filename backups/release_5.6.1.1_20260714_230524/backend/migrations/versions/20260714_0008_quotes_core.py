"""Crear módulo de cotizaciones.

Revision ID: 20260714_0008
Revises: 20260713_0007
Create Date: 2026-07-14
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "20260714_0008"
down_revision: str | None = "20260713_0007"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "cotizaciones",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("numero", sa.String(length=30), nullable=False),
        sa.Column("orden_id", sa.Integer(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("estado", sa.String(length=30), nullable=False, server_default="BORRADOR"),
        sa.Column("observaciones", sa.Text(), nullable=True),
        sa.Column("subtotal", sa.Float(), nullable=False, server_default="0"),
        sa.Column("descuento", sa.Float(), nullable=False, server_default="0"),
        sa.Column("iva", sa.Float(), nullable=False, server_default="0"),
        sa.Column("total", sa.Float(), nullable=False, server_default="0"),
        sa.Column("enviada_en", sa.DateTime(), nullable=True),
        sa.Column("aprobada_en", sa.DateTime(), nullable=True),
        sa.Column("rechazada_en", sa.DateTime(), nullable=True),
        sa.Column("motivo_rechazo", sa.Text(), nullable=True),
        sa.Column("created_by_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["orden_id"], ["ordenes_trabajo.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["created_by_id"], ["usuarios.id"]),
        sa.UniqueConstraint("numero"),
    )
    op.create_index("ix_cotizaciones_orden_id", "cotizaciones", ["orden_id"])
    op.create_index("ix_cotizaciones_estado", "cotizaciones", ["estado"])

    op.create_table(
        "cotizacion_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("cotizacion_id", sa.Integer(), nullable=False),
        sa.Column("tipo", sa.String(length=20), nullable=False),
        sa.Column("descripcion", sa.String(length=500), nullable=False),
        sa.Column("cantidad", sa.Float(), nullable=False, server_default="1"),
        sa.Column("precio_unitario", sa.Float(), nullable=False, server_default="0"),
        sa.Column("descuento", sa.Float(), nullable=False, server_default="0"),
        sa.Column("total", sa.Float(), nullable=False, server_default="0"),
        sa.Column("origen_id", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(
            ["cotizacion_id"],
            ["cotizaciones.id"],
            ondelete="CASCADE",
        ),
    )
    op.create_index(
        "ix_cotizacion_items_cotizacion_id",
        "cotizacion_items",
        ["cotizacion_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_cotizacion_items_cotizacion_id", table_name="cotizacion_items")
    op.drop_table("cotizacion_items")
    op.drop_index("ix_cotizaciones_estado", table_name="cotizaciones")
    op.drop_index("ix_cotizaciones_orden_id", table_name="cotizaciones")
    op.drop_table("cotizaciones")
