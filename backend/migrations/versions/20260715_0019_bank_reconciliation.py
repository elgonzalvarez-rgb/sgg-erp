"""bank reconciliation

Revision ID: 20260715_0019
Revises: 20260715_0018
"""

from alembic import op
import sqlalchemy as sa


revision = "20260715_0019"
down_revision = "20260715_0018"
branch_labels = None
depends_on = None


def _table_exists(name: str) -> bool:
    return sa.inspect(
        op.get_bind()
    ).has_table(name)


def upgrade() -> None:
    if _table_exists("movimientos_bancarios"):
        return

    op.create_table(
        "movimientos_bancarios",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "cuenta",
            sa.String(120),
            nullable=False,
        ),
        sa.Column(
            "banco",
            sa.String(120),
            nullable=False,
        ),
        sa.Column(
            "fecha",
            sa.DateTime(),
            nullable=False,
        ),
        sa.Column(
            "descripcion",
            sa.String(500),
            nullable=False,
        ),
        sa.Column(
            "referencia",
            sa.String(180),
            nullable=True,
        ),
        sa.Column(
            "monto",
            sa.Float(),
            nullable=False,
        ),
        sa.Column(
            "tipo",
            sa.String(20),
            nullable=False,
            server_default="EGRESO",
        ),
        sa.Column(
            "estado",
            sa.String(30),
            nullable=False,
            server_default="PENDIENTE",
        ),
        sa.Column(
            "pago_proveedor_id",
            sa.Integer(),
            sa.ForeignKey("pagos_proveedor.id"),
            nullable=True,
        ),
        sa.Column(
            "conciliado_por_id",
            sa.Integer(),
            sa.ForeignKey("usuarios.id"),
            nullable=True,
        ),
        sa.Column(
            "conciliado_en",
            sa.DateTime(),
            nullable=True,
        ),
        sa.Column(
            "observaciones",
            sa.Text(),
            nullable=True,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint(
            "pago_proveedor_id",
            name="uq_movimientos_bancarios_pago",
        ),
    )

    op.create_index(
        "ix_movimientos_bancarios_fecha",
        "movimientos_bancarios",
        ["fecha"],
    )
    op.create_index(
        "ix_movimientos_bancarios_estado",
        "movimientos_bancarios",
        ["estado"],
    )
    op.create_index(
        "ix_movimientos_bancarios_cuenta",
        "movimientos_bancarios",
        ["cuenta"],
    )


def downgrade() -> None:
    if _table_exists("movimientos_bancarios"):
        op.drop_table("movimientos_bancarios")
