"""purchase receipts and received quantities

Revision ID: 20260715_0014
Revises: 20260715_0013
"""

from alembic import op
import sqlalchemy as sa


revision = "20260715_0014"
down_revision = "20260715_0013"
branch_labels = None
depends_on = None


def _inspector():
    return sa.inspect(op.get_bind())


def _table_exists(name: str) -> bool:
    return _inspector().has_table(name)


def _column_exists(
    table_name: str,
    column_name: str,
) -> bool:
    if not _table_exists(table_name):
        return False

    return column_name in {
        column["name"]
        for column in _inspector().get_columns(
            table_name
        )
    }


def upgrade() -> None:
    if not _column_exists(
        "orden_compra_items",
        "cantidad_recibida",
    ):
        op.add_column(
            "orden_compra_items",
            sa.Column(
                "cantidad_recibida",
                sa.Float(),
                nullable=False,
                server_default="0",
            ),
        )

    if not _table_exists("recepciones_compra"):
        op.create_table(
            "recepciones_compra",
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
                "orden_compra_id",
                sa.Integer(),
                sa.ForeignKey(
                    "ordenes_compra.id",
                    ondelete="CASCADE",
                ),
                nullable=False,
            ),
            sa.Column(
                "fecha_recepcion",
                sa.DateTime(),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.Column(
                "documento_referencia",
                sa.String(120),
                nullable=True,
            ),
            sa.Column(
                "observaciones",
                sa.Text(),
                nullable=True,
            ),
            sa.Column(
                "recibido_por_id",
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
                name="uq_recepciones_compra_numero",
            ),
        )
        op.create_index(
            "ix_recepciones_compra_numero",
            "recepciones_compra",
            ["numero"],
        )
        op.create_index(
            "ix_recepciones_compra_orden_compra_id",
            "recepciones_compra",
            ["orden_compra_id"],
        )

    if not _table_exists("recepcion_compra_items"):
        op.create_table(
            "recepcion_compra_items",
            sa.Column(
                "id",
                sa.Integer(),
                primary_key=True,
            ),
            sa.Column(
                "recepcion_id",
                sa.Integer(),
                sa.ForeignKey(
                    "recepciones_compra.id",
                    ondelete="CASCADE",
                ),
                nullable=False,
            ),
            sa.Column(
                "orden_item_id",
                sa.Integer(),
                sa.ForeignKey(
                    "orden_compra_items.id"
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
                "cantidad",
                sa.Float(),
                nullable=False,
            ),
            sa.Column(
                "costo_unitario",
                sa.Float(),
                nullable=False,
                server_default="0",
            ),
            sa.Column(
                "stock_anterior",
                sa.Float(),
                nullable=False,
                server_default="0",
            ),
            sa.Column(
                "stock_nuevo",
                sa.Float(),
                nullable=False,
                server_default="0",
            ),
        )
        op.create_index(
            "ix_recepcion_compra_items_recepcion_id",
            "recepcion_compra_items",
            ["recepcion_id"],
        )
        op.create_index(
            "ix_recepcion_compra_items_orden_item_id",
            "recepcion_compra_items",
            ["orden_item_id"],
        )
        op.create_index(
            "ix_recepcion_compra_items_repuesto_id",
            "recepcion_compra_items",
            ["repuesto_id"],
        )


def downgrade() -> None:
    if _table_exists("recepcion_compra_items"):
        op.drop_table("recepcion_compra_items")

    if _table_exists("recepciones_compra"):
        op.drop_table("recepciones_compra")

    if _column_exists(
        "orden_compra_items",
        "cantidad_recibida",
    ):
        op.drop_column(
            "orden_compra_items",
            "cantidad_recibida",
        )
