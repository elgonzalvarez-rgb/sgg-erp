"""purchase requisitions

Revision ID: 20260715_0016
Revises: 20260715_0015
"""

from alembic import op
import sqlalchemy as sa


revision = "20260715_0016"
down_revision = "20260715_0015"
branch_labels = None
depends_on = None


def _table_exists(name: str) -> bool:
    return sa.inspect(
        op.get_bind()
    ).has_table(name)


def upgrade() -> None:
    if not _table_exists("solicitudes_compra"):
        op.create_table(
            "solicitudes_compra",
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
                "estado",
                sa.String(30),
                nullable=False,
                server_default="BORRADOR",
            ),
            sa.Column(
                "prioridad",
                sa.String(20),
                nullable=False,
                server_default="NORMAL",
            ),
            sa.Column(
                "centro_costo",
                sa.String(150),
                nullable=True,
            ),
            sa.Column(
                "motivo",
                sa.String(500),
                nullable=False,
            ),
            sa.Column(
                "observaciones",
                sa.Text(),
                nullable=True,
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
                "convertido_por_id",
                sa.Integer(),
                sa.ForeignKey("usuarios.id"),
                nullable=True,
            ),
            sa.Column(
                "orden_compra_id",
                sa.Integer(),
                sa.ForeignKey("ordenes_compra.id"),
                nullable=True,
            ),
            sa.Column(
                "motivo_rechazo",
                sa.Text(),
                nullable=True,
            ),
            sa.Column(
                "solicitada_en",
                sa.DateTime(),
                nullable=True,
            ),
            sa.Column(
                "aprobada_en",
                sa.DateTime(),
                nullable=True,
            ),
            sa.Column(
                "rechazada_en",
                sa.DateTime(),
                nullable=True,
            ),
            sa.Column(
                "convertida_en",
                sa.DateTime(),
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
                name="uq_solicitudes_compra_numero",
            ),
            sa.UniqueConstraint(
                "orden_compra_id",
                name="uq_solicitudes_compra_oc",
            ),
        )
        op.create_index(
            "ix_solicitudes_compra_numero",
            "solicitudes_compra",
            ["numero"],
        )
        op.create_index(
            "ix_solicitudes_compra_estado",
            "solicitudes_compra",
            ["estado"],
        )
        op.create_index(
            "ix_solicitudes_compra_prioridad",
            "solicitudes_compra",
            ["prioridad"],
        )

    if not _table_exists("solicitud_compra_items"):
        op.create_table(
            "solicitud_compra_items",
            sa.Column(
                "id",
                sa.Integer(),
                primary_key=True,
            ),
            sa.Column(
                "solicitud_id",
                sa.Integer(),
                sa.ForeignKey(
                    "solicitudes_compra.id",
                    ondelete="CASCADE",
                ),
                nullable=False,
            ),
            sa.Column(
                "repuesto_id",
                sa.Integer(),
                sa.ForeignKey("repuestos.id"),
                nullable=False,
            ),
            sa.Column(
                "descripcion",
                sa.String(300),
                nullable=False,
            ),
            sa.Column(
                "cantidad",
                sa.Float(),
                nullable=False,
                server_default="1",
            ),
            sa.Column(
                "observaciones",
                sa.Text(),
                nullable=True,
            ),
            sa.Column(
                "urgencia",
                sa.String(20),
                nullable=False,
                server_default="NORMAL",
            ),
        )
        op.create_index(
            "ix_solicitud_compra_items_solicitud_id",
            "solicitud_compra_items",
            ["solicitud_id"],
        )
        op.create_index(
            "ix_solicitud_compra_items_repuesto_id",
            "solicitud_compra_items",
            ["repuesto_id"],
        )


def downgrade() -> None:
    if _table_exists("solicitud_compra_items"):
        op.drop_table("solicitud_compra_items")

    if _table_exists("solicitudes_compra"):
        op.drop_table("solicitudes_compra")
