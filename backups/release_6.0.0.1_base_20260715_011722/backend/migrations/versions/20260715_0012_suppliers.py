"""suppliers and supplier catalog

Revision ID: 20260715_0012
Revises: 20260715_0011
"""

from alembic import op
import sqlalchemy as sa


revision = "20260715_0012"
down_revision = "20260715_0011"
branch_labels = None
depends_on = None


def _inspector():
    return sa.inspect(op.get_bind())


def _table_exists(name: str) -> bool:
    return _inspector().has_table(name)


def upgrade() -> None:
    if not _table_exists("proveedores"):
        op.create_table(
            "proveedores",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("rut", sa.String(20), nullable=False),
            sa.Column("razon_social", sa.String(200), nullable=False),
            sa.Column("nombre_fantasia", sa.String(200), nullable=True),
            sa.Column("giro", sa.String(200), nullable=True),
            sa.Column("contacto", sa.String(150), nullable=True),
            sa.Column("telefono", sa.String(40), nullable=True),
            sa.Column("email", sa.String(200), nullable=True),
            sa.Column("sitio_web", sa.String(250), nullable=True),
            sa.Column("direccion", sa.String(300), nullable=True),
            sa.Column("comuna", sa.String(100), nullable=True),
            sa.Column("ciudad", sa.String(100), nullable=True),
            sa.Column("region", sa.String(100), nullable=True),
            sa.Column("banco", sa.String(120), nullable=True),
            sa.Column("tipo_cuenta", sa.String(80), nullable=True),
            sa.Column("numero_cuenta", sa.String(100), nullable=True),
            sa.Column("condicion_pago", sa.String(120), nullable=True),
            sa.Column(
                "dias_credito",
                sa.Integer(),
                nullable=False,
                server_default="0",
            ),
            sa.Column(
                "plazo_entrega_dias",
                sa.Integer(),
                nullable=False,
                server_default="0",
            ),
            sa.Column("observaciones", sa.Text(), nullable=True),
            sa.Column(
                "activo",
                sa.Boolean(),
                nullable=False,
                server_default=sa.text("true"),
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
            sa.UniqueConstraint("rut", name="uq_proveedores_rut"),
        )
        op.create_index(
            "ix_proveedores_rut",
            "proveedores",
            ["rut"],
        )
        op.create_index(
            "ix_proveedores_razon_social",
            "proveedores",
            ["razon_social"],
        )

    if not _table_exists("proveedor_repuestos"):
        op.create_table(
            "proveedor_repuestos",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "proveedor_id",
                sa.Integer(),
                sa.ForeignKey(
                    "proveedores.id",
                    ondelete="CASCADE",
                ),
                nullable=False,
            ),
            sa.Column(
                "repuesto_id",
                sa.Integer(),
                sa.ForeignKey(
                    "repuestos.id",
                    ondelete="CASCADE",
                ),
                nullable=False,
            ),
            sa.Column(
                "codigo_proveedor",
                sa.String(100),
                nullable=True,
            ),
            sa.Column(
                "precio_ultimo",
                sa.Float(),
                nullable=False,
                server_default="0",
            ),
            sa.Column(
                "plazo_entrega_dias",
                sa.Integer(),
                nullable=False,
                server_default="0",
            ),
            sa.Column(
                "compra_minima",
                sa.Float(),
                nullable=False,
                server_default="1",
            ),
            sa.Column(
                "es_preferido",
                sa.Boolean(),
                nullable=False,
                server_default=sa.text("false"),
            ),
            sa.Column("observaciones", sa.Text(), nullable=True),
            sa.Column(
                "updated_at",
                sa.DateTime(),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.UniqueConstraint(
                "proveedor_id",
                "repuesto_id",
                name="uq_proveedor_repuesto",
            ),
        )
        op.create_index(
            "ix_proveedor_repuestos_proveedor_id",
            "proveedor_repuestos",
            ["proveedor_id"],
        )
        op.create_index(
            "ix_proveedor_repuestos_repuesto_id",
            "proveedor_repuestos",
            ["repuesto_id"],
        )


def downgrade() -> None:
    if _table_exists("proveedor_repuestos"):
        op.drop_table("proveedor_repuestos")

    if _table_exists("proveedores"):
        op.drop_table("proveedores")
