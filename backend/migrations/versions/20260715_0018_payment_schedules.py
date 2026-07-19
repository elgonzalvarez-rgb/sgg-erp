"""supplier payment schedules

Revision ID: 20260715_0018
Revises: 20260715_0017
"""

from alembic import op
import sqlalchemy as sa


revision = "20260715_0018"
down_revision = "20260715_0017"
branch_labels = None
depends_on = None


def _table_exists(name: str) -> bool:
    return sa.inspect(
        op.get_bind()
    ).has_table(name)


def upgrade() -> None:
    if _table_exists(
        "programaciones_pago_proveedor"
    ):
        return

    op.create_table(
        "programaciones_pago_proveedor",
        sa.Column(
            "id",
            sa.Integer(),
            primary_key=True,
        ),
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
            "fecha_programada",
            sa.DateTime(),
            nullable=False,
        ),
        sa.Column(
            "monto_programado",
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
            "cuenta_destino",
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
            "estado",
            sa.String(30),
            nullable=False,
            server_default="PENDIENTE_APROBACION",
        ),
        sa.Column(
            "solicitado_por_id",
            sa.Integer(),
            sa.ForeignKey("usuarios.id"),
            nullable=False,
        ),
        sa.Column(
            "aprobado_por_id",
            sa.Integer(),
            sa.ForeignKey("usuarios.id"),
            nullable=True,
        ),
        sa.Column(
            "rechazado_por_id",
            sa.Integer(),
            sa.ForeignKey("usuarios.id"),
            nullable=True,
        ),
        sa.Column(
            "ejecutado_por_id",
            sa.Integer(),
            sa.ForeignKey("usuarios.id"),
            nullable=True,
        ),
        sa.Column(
            "motivo_rechazo",
            sa.Text(),
            nullable=True,
        ),
        sa.Column(
            "solicitado_en",
            sa.DateTime(),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "aprobado_en",
            sa.DateTime(),
            nullable=True,
        ),
        sa.Column(
            "rechazado_en",
            sa.DateTime(),
            nullable=True,
        ),
        sa.Column(
            "ejecutado_en",
            sa.DateTime(),
            nullable=True,
        ),
        sa.Column(
            "pago_id",
            sa.Integer(),
            sa.ForeignKey("pagos_proveedor.id"),
            nullable=True,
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
            "numero",
            name=(
                "uq_programaciones_pago_"
                "proveedor_numero"
            ),
        ),
        sa.UniqueConstraint(
            "pago_id",
            name=(
                "uq_programaciones_pago_"
                "proveedor_pago"
            ),
        ),
    )

    op.create_index(
        "ix_programaciones_pago_factura_id",
        "programaciones_pago_proveedor",
        ["factura_id"],
    )
    op.create_index(
        "ix_programaciones_pago_fecha",
        "programaciones_pago_proveedor",
        ["fecha_programada"],
    )
    op.create_index(
        "ix_programaciones_pago_estado",
        "programaciones_pago_proveedor",
        ["estado"],
    )


def downgrade() -> None:
    if _table_exists(
        "programaciones_pago_proveedor"
    ):
        op.drop_table(
            "programaciones_pago_proveedor"
        )
