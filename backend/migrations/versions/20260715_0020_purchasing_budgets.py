"""purchasing budgets

Revision ID: 20260715_0020
Revises: 20260715_0019
"""

from alembic import op
import sqlalchemy as sa


revision = "20260715_0020"
down_revision = "20260715_0019"
branch_labels = None
depends_on = None


def _table_exists(name: str) -> bool:
    return sa.inspect(
        op.get_bind()
    ).has_table(name)


def upgrade() -> None:
    if _table_exists("presupuestos_compra"):
        return

    op.create_table(
        "presupuestos_compra",
        sa.Column(
            "id",
            sa.Integer(),
            primary_key=True,
        ),
        sa.Column(
            "nombre",
            sa.String(180),
            nullable=False,
        ),
        sa.Column(
            "anio",
            sa.Integer(),
            nullable=False,
        ),
        sa.Column(
            "mes",
            sa.Integer(),
            nullable=False,
        ),
        sa.Column(
            "proveedor_id",
            sa.Integer(),
            sa.ForeignKey("proveedores.id"),
            nullable=True,
        ),
        sa.Column(
            "centro_costo",
            sa.String(150),
            nullable=True,
        ),
        sa.Column(
            "categoria",
            sa.String(150),
            nullable=True,
        ),
        sa.Column(
            "monto_presupuestado",
            sa.Float(),
            nullable=False,
        ),
        sa.Column(
            "umbral_alerta",
            sa.Float(),
            nullable=False,
            server_default="90",
        ),
        sa.Column(
            "estado",
            sa.String(20),
            nullable=False,
            server_default="ACTIVO",
        ),
        sa.Column(
            "observaciones",
            sa.Text(),
            nullable=True,
        ),
        sa.Column(
            "creado_por_id",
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
    )

    op.create_index(
        "ix_presupuestos_compra_periodo",
        "presupuestos_compra",
        ["anio", "mes"],
    )
    op.create_index(
        "ix_presupuestos_compra_proveedor",
        "presupuestos_compra",
        ["proveedor_id"],
    )
    op.create_index(
        "ix_presupuestos_compra_estado",
        "presupuestos_compra",
        ["estado"],
    )


def downgrade() -> None:
    if _table_exists("presupuestos_compra"):
        op.drop_table("presupuestos_compra")
