"""cash flow projection

Revision ID: 20260715_0021
Revises: 20260715_0020
"""

from alembic import op
import sqlalchemy as sa


revision = "20260715_0021"
down_revision = "20260715_0020"
branch_labels = None
depends_on = None


def _table_exists(name: str) -> bool:
    return sa.inspect(
        op.get_bind()
    ).has_table(name)


def upgrade() -> None:
    if not _table_exists(
        "escenarios_flujo_caja"
    ):
        op.create_table(
            "escenarios_flujo_caja",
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
                "descripcion",
                sa.Text(),
                nullable=True,
            ),
            sa.Column(
                "saldo_inicial",
                sa.Float(),
                nullable=False,
                server_default="0",
            ),
            sa.Column(
                "horizonte_dias",
                sa.Integer(),
                nullable=False,
                server_default="30",
            ),
            sa.Column(
                "estado",
                sa.String(20),
                nullable=False,
                server_default="ACTIVO",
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
            "ix_escenarios_flujo_caja_estado",
            "escenarios_flujo_caja",
            ["estado"],
        )

    if not _table_exists(
        "movimientos_flujo_caja_proyectado"
    ):
        op.create_table(
            "movimientos_flujo_caja_proyectado",
            sa.Column(
                "id",
                sa.Integer(),
                primary_key=True,
            ),
            sa.Column(
                "escenario_id",
                sa.Integer(),
                sa.ForeignKey(
                    "escenarios_flujo_caja.id",
                    ondelete="CASCADE",
                ),
                nullable=False,
            ),
            sa.Column(
                "fecha",
                sa.DateTime(),
                nullable=False,
            ),
            sa.Column(
                "tipo",
                sa.String(20),
                nullable=False,
            ),
            sa.Column(
                "categoria",
                sa.String(150),
                nullable=True,
            ),
            sa.Column(
                "descripcion",
                sa.String(500),
                nullable=False,
            ),
            sa.Column(
                "monto",
                sa.Float(),
                nullable=False,
            ),
            sa.Column(
                "probabilidad",
                sa.Float(),
                nullable=False,
                server_default="100",
            ),
            sa.Column(
                "origen",
                sa.String(30),
                nullable=False,
                server_default="MANUAL",
            ),
            sa.Column(
                "referencia",
                sa.String(180),
                nullable=True,
            ),
            sa.Column(
                "created_at",
                sa.DateTime(),
                nullable=False,
                server_default=sa.func.now(),
            ),
        )

        op.create_index(
            "ix_movimientos_flujo_escenario",
            "movimientos_flujo_caja_proyectado",
            ["escenario_id"],
        )
        op.create_index(
            "ix_movimientos_flujo_fecha",
            "movimientos_flujo_caja_proyectado",
            ["fecha"],
        )
        op.create_index(
            "ix_movimientos_flujo_tipo",
            "movimientos_flujo_caja_proyectado",
            ["tipo"],
        )


def downgrade() -> None:
    if _table_exists(
        "movimientos_flujo_caja_proyectado"
    ):
        op.drop_table(
            "movimientos_flujo_caja_proyectado"
        )

    if _table_exists(
        "escenarios_flujo_caja"
    ):
        op.drop_table(
            "escenarios_flujo_caja"
        )
