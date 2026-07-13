"""Sprint 4.1: reception intelligent core.

Revision ID: 20260713_0002
Revises: 20260713_0001
Create Date: 2026-07-13
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa

revision: str = "20260713_0002"
down_revision: str | None = "20260713_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    connection = op.get_bind()
    connection.execute(
        sa.text(
            """
            INSERT INTO permissions (code, name, module, description)
            VALUES ('receptions.cancel', 'Cancelar recepciones', 'receptions', 'Permite cancelar recepciones sin OT')
            ON CONFLICT (code) DO NOTHING
            """
        )
    )
    connection.execute(
        sa.text(
            """
            INSERT INTO role_permissions (role_id, permission_id)
            SELECT r.id, p.id
            FROM roles r
            JOIN permissions p ON p.code = 'receptions.cancel'
            WHERE r.code IN ('ADMIN', 'SUPERVISOR')
            ON CONFLICT DO NOTHING
            """
        )
    )
    op.execute("CREATE SEQUENCE IF NOT EXISTS sgg_reception_number_seq START WITH 1 INCREMENT BY 1")
    op.execute("CREATE SEQUENCE IF NOT EXISTS sgg_work_order_number_seq START WITH 1 INCREMENT BY 1")
    op.execute(
        """
        SELECT setval(
            'sgg_work_order_number_seq',
            GREATEST(
                COALESCE((SELECT MAX(NULLIF(regexp_replace(numero_ot, '[^0-9]', '', 'g'), '')::bigint) FROM ordenes_trabajo), 0) + 1,
                1
            ),
            false
        )
        """
    )

    op.create_table(
        "receptions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("numero", sa.String(length=30), nullable=False),
        sa.Column("cliente_id", sa.Integer(), nullable=False),
        sa.Column("vehiculo_id", sa.Integer(), nullable=False),
        sa.Column("recepcionista_id", sa.Integer(), nullable=False),
        sa.Column("orden_trabajo_id", sa.Integer(), nullable=True),
        sa.Column("estado", sa.String(length=30), nullable=False, server_default="RECIBIDA"),
        sa.Column("prioridad", sa.String(length=20), nullable=False, server_default="NORMAL"),
        sa.Column("motivo_ingreso", sa.Text(), nullable=False),
        sa.Column("kilometraje", sa.Integer(), nullable=True),
        sa.Column("horometro", sa.Integer(), nullable=True),
        sa.Column("nivel_combustible", sa.String(length=20), nullable=True),
        sa.Column("observaciones", sa.Text(), nullable=True),
        sa.Column("danos_visibles", sa.Text(), nullable=True),
        sa.Column("fecha_recepcion", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("cancelada_en", sa.DateTime(timezone=True), nullable=True),
        sa.Column("cancelada_por_id", sa.Integer(), nullable=True),
        sa.Column("motivo_cancelacion", sa.Text(), nullable=True),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("kilometraje IS NULL OR kilometraje >= 0", name="ck_receptions_kilometraje_nonnegative"),
        sa.CheckConstraint("horometro IS NULL OR horometro >= 0", name="ck_receptions_horometro_nonnegative"),
        sa.ForeignKeyConstraint(["cliente_id"], ["clientes.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["vehiculo_id"], ["vehiculos.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["recepcionista_id"], ["usuarios.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["cancelada_por_id"], ["usuarios.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["orden_trabajo_id"], ["ordenes_trabajo.id"], ondelete="SET NULL"),
        sa.UniqueConstraint("numero", name="uq_receptions_numero"),
        sa.UniqueConstraint("orden_trabajo_id", name="uq_receptions_orden_trabajo_id"),
    )
    for name, cols in (
        ("ix_receptions_numero", ["numero"]),
        ("ix_receptions_cliente_id", ["cliente_id"]),
        ("ix_receptions_vehiculo_id", ["vehiculo_id"]),
        ("ix_receptions_recepcionista_id", ["recepcionista_id"]),
        ("ix_receptions_orden_trabajo_id", ["orden_trabajo_id"]),
        ("ix_receptions_estado", ["estado"]),
        ("ix_receptions_prioridad", ["prioridad"]),
        ("ix_receptions_fecha_recepcion", ["fecha_recepcion"]),
    ):
        op.create_index(name, "receptions", cols)

    op.create_table(
        "reception_checklist_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("reception_id", sa.Integer(), nullable=False),
        sa.Column("codigo", sa.String(length=60), nullable=False),
        sa.Column("nombre", sa.String(length=120), nullable=False),
        sa.Column("estado", sa.String(length=30), nullable=False, server_default="BUENO"),
        sa.Column("comentario", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["reception_id"], ["receptions.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("reception_id", "codigo", name="uq_reception_checklist_code"),
    )
    op.create_index("ix_reception_checklist_items_reception_id", "reception_checklist_items", ["reception_id"])

    op.create_table(
        "reception_accessories",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("reception_id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=120), nullable=False),
        sa.Column("entregado", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("observacion", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["reception_id"], ["receptions.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_reception_accessories_reception_id", "reception_accessories", ["reception_id"])


def downgrade() -> None:
    op.drop_index("ix_reception_accessories_reception_id", table_name="reception_accessories")
    op.drop_table("reception_accessories")
    op.drop_index("ix_reception_checklist_items_reception_id", table_name="reception_checklist_items")
    op.drop_table("reception_checklist_items")
    for name in (
        "ix_receptions_fecha_recepcion", "ix_receptions_prioridad", "ix_receptions_estado",
        "ix_receptions_orden_trabajo_id", "ix_receptions_recepcionista_id",
        "ix_receptions_vehiculo_id", "ix_receptions_cliente_id", "ix_receptions_numero",
    ):
        op.drop_index(name, table_name="receptions")
    op.drop_table("receptions")
    op.execute("DELETE FROM role_permissions WHERE permission_id IN (SELECT id FROM permissions WHERE code = 'receptions.cancel')")
    op.execute("DELETE FROM permissions WHERE code = 'receptions.cancel'")
    op.execute("DROP SEQUENCE IF EXISTS sgg_reception_number_seq")
    op.execute("DROP SEQUENCE IF EXISTS sgg_work_order_number_seq")
