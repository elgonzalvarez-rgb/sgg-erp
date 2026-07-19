"""purchase order email history

Revision ID: 20260715_0015
Revises: 20260715_0014
"""

from alembic import op
import sqlalchemy as sa


revision = "20260715_0015"
down_revision = "20260715_0014"
branch_labels = None
depends_on = None


def _table_exists(name: str) -> bool:
    return sa.inspect(
        op.get_bind()
    ).has_table(name)


def upgrade() -> None:
    if _table_exists("orden_compra_envios"):
        return

    op.create_table(
        "orden_compra_envios",
        sa.Column(
            "id",
            sa.Integer(),
            primary_key=True,
        ),
        sa.Column(
            "orden_compra_id",
            sa.Integer(),
            sa.ForeignKey(
                "ordenes_compra.id",
                ondelete="CASCADE",
            ),
            nullable=False,
        ),
        sa.Column(
            "destinatario",
            sa.String(250),
            nullable=False,
        ),
        sa.Column(
            "copia",
            sa.String(1000),
            nullable=True,
        ),
        sa.Column(
            "asunto",
            sa.String(300),
            nullable=False,
        ),
        sa.Column(
            "mensaje",
            sa.Text(),
            nullable=True,
        ),
        sa.Column(
            "estado",
            sa.String(30),
            nullable=False,
            server_default="ENVIADO",
        ),
        sa.Column(
            "error",
            sa.Text(),
            nullable=True,
        ),
        sa.Column(
            "enviado_por_id",
            sa.Integer(),
            sa.ForeignKey("usuarios.id"),
            nullable=False,
        ),
        sa.Column(
            "enviado_en",
            sa.DateTime(),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )

    op.create_index(
        "ix_orden_compra_envios_orden_compra_id",
        "orden_compra_envios",
        ["orden_compra_id"],
    )
    op.create_index(
        "ix_orden_compra_envios_enviado_en",
        "orden_compra_envios",
        ["enviado_en"],
    )


def downgrade() -> None:
    if _table_exists("orden_compra_envios"):
        op.drop_table("orden_compra_envios")
