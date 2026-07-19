"""scheduling persistence phase 1
Revision ID: 20260716_0023
Revises: 20260715_0022
"""
from alembic import op
import sqlalchemy as sa
revision="20260716_0023"; down_revision="20260715_0022"; branch_labels=None; depends_on=None

def exists(name): return sa.inspect(op.get_bind()).has_table(name)
def upgrade():
    if not exists("workshop_resources"):
        op.create_table("workshop_resources",sa.Column("id",sa.Integer(),primary_key=True),sa.Column("resource_type",sa.String(30),nullable=False),sa.Column("code",sa.String(60),nullable=False),sa.Column("name",sa.String(150),nullable=False),sa.Column("capacity_hours",sa.Float(),nullable=False,server_default="8"),sa.Column("active",sa.Boolean(),nullable=False,server_default=sa.true()),sa.Column("created_at",sa.DateTime(timezone=True),nullable=False,server_default=sa.func.now()),sa.Column("updated_at",sa.DateTime(timezone=True),nullable=False,server_default=sa.func.now()),sa.UniqueConstraint("resource_type","code",name="uq_workshop_resource_type_code"))
        op.create_index("ix_workshop_resources_type","workshop_resources",["resource_type"]); op.create_index("ix_workshop_resources_name","workshop_resources",["name"])
    if not exists("schedule_events"):
        op.create_table("schedule_events",sa.Column("id",sa.Integer(),primary_key=True),sa.Column("client_uid",sa.String(120),nullable=False),sa.Column("title",sa.String(220),nullable=False),sa.Column("event_type",sa.String(30),nullable=False,server_default="RECORDATORIO"),sa.Column("status",sa.String(30),nullable=False,server_default="PROGRAMADA"),sa.Column("start_at",sa.DateTime(timezone=True),nullable=False),sa.Column("end_at",sa.DateTime(timezone=True),nullable=False),sa.Column("estimated_hours",sa.Float(),nullable=False,server_default="1"),sa.Column("client_id",sa.Integer(),sa.ForeignKey("clientes.id",ondelete="SET NULL")),sa.Column("vehicle_id",sa.Integer(),sa.ForeignKey("vehiculos.id",ondelete="SET NULL")),sa.Column("reception_id",sa.Integer(),sa.ForeignKey("receptions.id",ondelete="SET NULL")),sa.Column("work_order_id",sa.Integer(),sa.ForeignKey("ordenes_trabajo.id",ondelete="SET NULL")),sa.Column("mechanic_resource_id",sa.Integer(),sa.ForeignKey("workshop_resources.id",ondelete="SET NULL")),sa.Column("bay_resource_id",sa.Integer(),sa.ForeignKey("workshop_resources.id",ondelete="SET NULL")),sa.Column("lift_resource_id",sa.Integer(),sa.ForeignKey("workshop_resources.id",ondelete="SET NULL")),sa.Column("client_name",sa.String(200)),sa.Column("vehicle_label",sa.String(120)),sa.Column("responsible",sa.String(150)),sa.Column("notes",sa.Text()),sa.Column("active",sa.Boolean(),nullable=False,server_default=sa.true()),sa.Column("version",sa.Integer(),nullable=False,server_default="1"),sa.Column("created_by_id",sa.Integer(),sa.ForeignKey("usuarios.id"),nullable=False),sa.Column("updated_by_id",sa.Integer(),sa.ForeignKey("usuarios.id"),nullable=False),sa.Column("created_at",sa.DateTime(timezone=True),nullable=False,server_default=sa.func.now()),sa.Column("updated_at",sa.DateTime(timezone=True),nullable=False,server_default=sa.func.now()),sa.CheckConstraint("end_at > start_at",name="ck_schedule_event_valid_range"),sa.CheckConstraint("estimated_hours > 0",name="ck_schedule_event_positive_hours"),sa.UniqueConstraint("client_uid",name="uq_schedule_event_client_uid"))
        for name,cols in [("ix_schedule_events_start",["start_at"]),("ix_schedule_events_status",["status"]),("ix_schedule_events_mechanic",["mechanic_resource_id"]),("ix_schedule_events_bay",["bay_resource_id"]),("ix_schedule_events_lift",["lift_resource_id"])]: op.create_index(name,"schedule_events",cols)
    if not exists("schedule_event_history"):
        op.create_table("schedule_event_history",sa.Column("id",sa.Integer(),primary_key=True),sa.Column("event_id",sa.Integer(),sa.ForeignKey("schedule_events.id",ondelete="CASCADE"),nullable=False),sa.Column("action",sa.String(50),nullable=False),sa.Column("previous_values",sa.Text()),sa.Column("new_values",sa.Text()),sa.Column("reason",sa.String(500)),sa.Column("user_id",sa.Integer(),sa.ForeignKey("usuarios.id"),nullable=False),sa.Column("created_at",sa.DateTime(timezone=True),nullable=False,server_default=sa.func.now()))
        op.create_index("ix_schedule_history_event","schedule_event_history",["event_id"])
def downgrade():
    if exists("schedule_event_history"): op.drop_table("schedule_event_history")
    if exists("schedule_events"): op.drop_table("schedule_events")
    if exists("workshop_resources"): op.drop_table("workshop_resources")
