"""inventory reservations for work orders
Revision ID: 20260717_0024
Revises: 20260716_0023
"""
from alembic import op
import sqlalchemy as sa
revision = "20260717_0024"
down_revision = "20260716_0023"
branch_labels = None
depends_on = None

def upgrade():
    bind = op.get_bind()
    if not sa.inspect(bind).has_table("inventory_reservations"):
        op.create_table("inventory_reservations",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("work_order_id", sa.Integer(), sa.ForeignKey("ordenes_trabajo.id", ondelete="CASCADE"), nullable=False),
            sa.Column("spare_part_id", sa.Integer(), sa.ForeignKey("repuestos.id", ondelete="CASCADE"), nullable=False),
            sa.Column("quantity", sa.Float(), nullable=False),
            sa.Column("status", sa.String(20), nullable=False, server_default="RESERVED"),
            sa.Column("created_by_id", sa.Integer(), sa.ForeignKey("usuarios.id"), nullable=True),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
            sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
            sa.CheckConstraint("quantity > 0", name="ck_inventory_reservation_quantity"),
            sa.UniqueConstraint("work_order_id", "spare_part_id", "status", name="uq_inventory_reservation_active"),
        )
        op.create_index("ix_inventory_reservation_order", "inventory_reservations", ["work_order_id"])
        op.create_index("ix_inventory_reservation_part", "inventory_reservations", ["spare_part_id"])
        op.create_index("ix_inventory_reservation_status", "inventory_reservations", ["status"])

def downgrade():
    if sa.inspect(op.get_bind()).has_table("inventory_reservations"):
        op.drop_table("inventory_reservations")
