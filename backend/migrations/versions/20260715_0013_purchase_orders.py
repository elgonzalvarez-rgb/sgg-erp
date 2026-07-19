"""purchase orders

Revision ID: 20260715_0013
Revises: 20260715_0012
"""

from alembic import op
import sqlalchemy as sa


revision = "20260715_0013"
down_revision = "20260715_0012"
branch_labels = None
depends_on = None


def _inspector():
    return sa.inspect(op.get_bind())


def _table_exists(name: str) -> bool:
    return _inspector().has_table(name)


def upgrade() -> None:
    if not _table_exists("ordenes_compra"):
        op.create_table(
            "ordenes_compra",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("numero", sa.String(30), nullable=False),
            sa.Column(
                "proveedor_id",
                sa.Integer(),
                sa.ForeignKey("proveedores.id"),
                nullable=False,
            ),
            sa.Column(
                "estado",
                sa.String(30),
                nullable=False,
                server_default="BORRADOR",
            ),
            sa.Column(
                "fecha_emision",
                sa.DateTime(),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.Column("fecha_entrega_estimada", sa.DateTime(), nullable=True),
            sa.Column("moneda", sa.String(10), nullable=False, server_default="CLP"),
            sa.Column("observaciones", sa.Text(), nullable=True),
            sa.Column("subtotal", sa.Float(), nullable=False, server_default="0"),
            sa.Column("descuento", sa.Float(), nullable=False, server_default="0"),
            sa.Column("iva", sa.Float(), nullable=False, server_default="0"),
            sa.Column("total", sa.Float(), nullable=False, server_default="0"),
            sa.Column(
                "created_by_id",
                sa.Integer(),
                sa.ForeignKey("usuarios.id"),
                nullable=False,
            ),
            sa.Column(
                "created_at",
                sa.DateTime(),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.Column(
                "updated_at",
                sa.DateTime(),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.UniqueConstraint("numero", name="uq_ordenes_compra_numero"),
        )
        op.create_index(
            "ix_ordenes_compra_numero",
            "ordenes_compra",
            ["numero"],
        )
        op.create_index(
            "ix_ordenes_compra_estado",
            "ordenes_compra",
            ["estado"],
        )
        op.create_index(
            "ix_ordenes_compra_proveedor_id",
            "ordenes_compra",
            ["proveedor_id"],
        )

    if not _table_exists("orden_compra_items"):
        op.create_table(
            "orden_compra_items",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "orden_compra_id",
                sa.Integer(),
                sa.ForeignKey("ordenes_compra.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "repuesto_id",
                sa.Integer(),
                sa.ForeignKey("repuestos.id"),
                nullable=False,
            ),
            sa.Column("descripcion", sa.String(300), nullable=False),
            sa.Column("cantidad", sa.Float(), nullable=False, server_default="1"),
            sa.Column(
                "precio_unitario",
                sa.Float(),
                nullable=False,
                server_default="0",
            ),
            sa.Column("descuento", sa.Float(), nullable=False, server_default="0"),
            sa.Column("total", sa.Float(), nullable=False, server_default="0"),
        )
        op.create_index(
            "ix_orden_compra_items_orden_compra_id",
            "orden_compra_items",
            ["orden_compra_id"],
        )
        op.create_index(
            "ix_orden_compra_items_repuesto_id",
            "orden_compra_items",
            ["repuesto_id"],
        )


def downgrade() -> None:
    if _table_exists("orden_compra_items"):
        op.drop_table("orden_compra_items")
    if _table_exists("ordenes_compra"):
        op.drop_table("ordenes_compra")
