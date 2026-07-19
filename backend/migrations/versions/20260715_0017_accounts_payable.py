"""accounts payable

Revision ID: 20260715_0017
Revises: 20260715_0016
"""

from alembic import op
import sqlalchemy as sa


revision = "20260715_0017"
down_revision = "20260715_0016"
branch_labels = None
depends_on = None


def _table_exists(name: str) -> bool:
    return sa.inspect(op.get_bind()).has_table(name)


def upgrade() -> None:
    if not _table_exists("facturas_proveedor"):
        op.create_table(
            "facturas_proveedor",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "numero_interno",
                sa.String(30),
                nullable=False,
            ),
            sa.Column(
                "folio",
                sa.String(80),
                nullable=False,
            ),
            sa.Column(
                "tipo_documento",
                sa.String(30),
                nullable=False,
                server_default="FACTURA",
            ),
            sa.Column(
                "proveedor_id",
                sa.Integer(),
                sa.ForeignKey("proveedores.id"),
                nullable=False,
            ),
            sa.Column(
                "orden_compra_id",
                sa.Integer(),
                sa.ForeignKey("ordenes_compra.id"),
                nullable=True,
            ),
            sa.Column(
                "fecha_emision",
                sa.DateTime(),
                nullable=False,
            ),
            sa.Column(
                "fecha_vencimiento",
                sa.DateTime(),
                nullable=False,
            ),
            sa.Column(
                "moneda",
                sa.String(10),
                nullable=False,
                server_default="CLP",
            ),
            sa.Column(
                "neto",
                sa.Float(),
                nullable=False,
                server_default="0",
            ),
            sa.Column(
                "iva",
                sa.Float(),
                nullable=False,
                server_default="0",
            ),
            sa.Column(
                "total",
                sa.Float(),
                nullable=False,
                server_default="0",
            ),
            sa.Column(
                "pagado",
                sa.Float(),
                nullable=False,
                server_default="0",
            ),
            sa.Column(
                "saldo",
                sa.Float(),
                nullable=False,
                server_default="0",
            ),
            sa.Column(
                "estado",
                sa.String(30),
                nullable=False,
                server_default="PENDIENTE",
            ),
            sa.Column(
                "referencia",
                sa.String(150),
                nullable=True,
            ),
            sa.Column(
                "observaciones",
                sa.Text(),
                nullable=True,
            ),
            sa.Column(
                "registrado_por_id",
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
            sa.UniqueConstraint(
                "numero_interno",
                name="uq_facturas_proveedor_numero",
            ),
        )
        op.create_index(
            "ix_facturas_proveedor_folio",
            "facturas_proveedor",
            ["folio"],
        )
        op.create_index(
            "ix_facturas_proveedor_proveedor_id",
            "facturas_proveedor",
            ["proveedor_id"],
        )
        op.create_index(
            "ix_facturas_proveedor_estado",
            "facturas_proveedor",
            ["estado"],
        )
        op.create_index(
            "ix_facturas_proveedor_vencimiento",
            "facturas_proveedor",
            ["fecha_vencimiento"],
        )

    if not _table_exists("pagos_proveedor"):
        op.create_table(
            "pagos_proveedor",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "numero",
                sa.String(30),
                nullable=False,
            ),
            sa.Column(
                "factura_id",
                sa.Integer(),
                sa.ForeignKey(
                    "facturas_proveedor.id",
                    ondelete="CASCADE",
                ),
                nullable=False,
            ),
            sa.Column(
                "fecha_pago",
                sa.DateTime(),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.Column(
                "monto",
                sa.Float(),
                nullable=False,
            ),
            sa.Column(
                "medio_pago",
                sa.String(40),
                nullable=False,
                server_default="TRANSFERENCIA",
            ),
            sa.Column(
                "banco",
                sa.String(120),
                nullable=True,
            ),
            sa.Column(
                "referencia",
                sa.String(150),
                nullable=True,
            ),
            sa.Column(
                "observaciones",
                sa.Text(),
                nullable=True,
            ),
            sa.Column(
                "registrado_por_id",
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
            sa.UniqueConstraint(
                "numero",
                name="uq_pagos_proveedor_numero",
            ),
        )
        op.create_index(
            "ix_pagos_proveedor_factura_id",
            "pagos_proveedor",
            ["factura_id"],
        )
        op.create_index(
            "ix_pagos_proveedor_fecha_pago",
            "pagos_proveedor",
            ["fecha_pago"],
        )


def downgrade() -> None:
    if _table_exists("pagos_proveedor"):
        op.drop_table("pagos_proveedor")

    if _table_exists("facturas_proveedor"):
        op.drop_table("facturas_proveedor")
