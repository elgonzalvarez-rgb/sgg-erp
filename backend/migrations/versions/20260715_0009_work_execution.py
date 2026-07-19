"""work execution sessions

Revision ID: 20260715_0009
Revises: 20260714_0008
Create Date: 2026-07-15
"""

from alembic import op
import sqlalchemy as sa

revision = "20260715_0009"
down_revision = "20260714_0008"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "ejecuciones_ot",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("orden_id", sa.Integer(), nullable=False),
        sa.Column("mecanico_id", sa.Integer(), nullable=False),
        sa.Column("iniciado_por_id", sa.Integer(), nullable=False),
        sa.Column("estado", sa.String(length=20), nullable=False, server_default="EN_CURSO"),
        sa.Column("iniciado_en", sa.DateTime(), nullable=False),
        sa.Column("pausado_en", sa.DateTime(), nullable=True),
        sa.Column("finalizado_en", sa.DateTime(), nullable=True),
        sa.Column("segundos_acumulados", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("comentario", sa.String(length=1000), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["orden_id"], ["ordenes_trabajo.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["mecanico_id"], ["usuarios.id"]),
        sa.ForeignKeyConstraint(["iniciado_por_id"], ["usuarios.id"]),
    )
    op.create_index("ix_ejecuciones_ot_orden_id", "ejecuciones_ot", ["orden_id"])
    op.create_index("ix_ejecuciones_ot_mecanico_id", "ejecuciones_ot", ["mecanico_id"])
    op.create_index("ix_ejecuciones_ot_estado", "ejecuciones_ot", ["estado"])


def downgrade():
    op.drop_index("ix_ejecuciones_ot_estado", table_name="ejecuciones_ot")
    op.drop_index("ix_ejecuciones_ot_mecanico_id", table_name="ejecuciones_ot")
    op.drop_index("ix_ejecuciones_ot_orden_id", table_name="ejecuciones_ot")
    op.drop_table("ejecuciones_ot")
