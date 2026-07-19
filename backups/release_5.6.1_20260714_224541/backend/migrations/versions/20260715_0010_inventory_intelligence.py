"""inventory intelligence

Revision ID: 20260715_0010
Revises: 20260715_0009
Create Date: 2026-07-15
"""
from alembic import op
import sqlalchemy as sa

revision = "20260715_0010"
down_revision = "20260715_0009"
branch_labels = None
depends_on = None

def upgrade():
    op.add_column("repuestos", sa.Column("stock_minimo", sa.Float(), nullable=False, server_default="0"))
    op.add_column("repuestos", sa.Column("ubicacion", sa.String(length=120), nullable=True))
    op.add_column("repuestos", sa.Column("activo", sa.Boolean(), nullable=False, server_default=sa.true()))
    op.add_column("repuestos", sa.Column("created_at", sa.DateTime(), nullable=True))
    op.add_column("repuestos", sa.Column("updated_at", sa.DateTime(), nullable=True))
    op.add_column("repuestos_ot", sa.Column("repuesto_id", sa.Integer(), nullable=True))
    op.create_foreign_key("fk_repuestos_ot_repuesto_id", "repuestos_ot", "repuestos", ["repuesto_id"], ["id"], ondelete="SET NULL")
    op.create_index("ix_repuestos_ot_repuesto_id", "repuestos_ot", ["repuesto_id"])
    op.create_table(
        "movimientos_inventario",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("repuesto_id", sa.Integer(), nullable=False),
        sa.Column("orden_id", sa.Integer(), nullable=True),
        sa.Column("usuario_id", sa.Integer(), nullable=True),
        sa.Column("tipo", sa.String(length=20), nullable=False),
        sa.Column("cantidad", sa.Float(), nullable=False),
        sa.Column("stock_anterior", sa.Float(), nullable=False),
        sa.Column("stock_nuevo", sa.Float(), nullable=False),
        sa.Column("costo_unitario", sa.Float(), nullable=False, server_default="0"),
        sa.Column("motivo", sa.String(length=500), nullable=True),
        sa.Column("referencia", sa.String(length=120), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["repuesto_id"], ["repuestos.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["orden_id"], ["ordenes_trabajo.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["usuario_id"], ["usuarios.id"]),
    )
    op.create_index("ix_movimientos_inventario_repuesto_id", "movimientos_inventario", ["repuesto_id"])
    op.create_index("ix_movimientos_inventario_orden_id", "movimientos_inventario", ["orden_id"])
    op.create_index("ix_movimientos_inventario_created_at", "movimientos_inventario", ["created_at"])

def downgrade():
    op.drop_table("movimientos_inventario")
    op.drop_index("ix_repuestos_ot_repuesto_id", table_name="repuestos_ot")
    op.drop_constraint("fk_repuestos_ot_repuesto_id", "repuestos_ot", type_="foreignkey")
    op.drop_column("repuestos_ot", "repuesto_id")
    for name in ("updated_at", "created_at", "activo", "ubicacion", "stock_minimo"):
        op.drop_column("repuestos", name)
