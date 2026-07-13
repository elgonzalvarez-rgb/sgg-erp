"""RBAC: roles, permissions and user role relation.

Revision ID: 20260713_0001
Revises:
Create Date: 2026-07-13
"""

from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa

revision: str = "20260713_0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


ROLE_ROWS = (
    ("ADMIN", "Administrador", "Acceso completo a la plataforma."),
    ("SUPERVISOR", "Supervisor", "Supervisa clientes, flota y taller."),
    ("MECHANIC", "Mecánico", "Ejecuta trabajos técnicos."),
    ("WAREHOUSE", "Bodega", "Administra inventario y entregas."),
    ("CLIENT", "Cliente", "Acceso al portal de cliente."),
)

PERMISSION_ROWS = (
    ("dashboard.view", "Ver dashboard", "dashboard"),
    ("users.view", "Ver usuarios", "users"),
    ("users.create", "Crear usuarios", "users"),
    ("users.update", "Editar usuarios", "users"),
    ("users.deactivate", "Activar o desactivar usuarios", "users"),
    ("roles.view", "Ver roles y permisos", "security"),
    ("roles.manage", "Administrar roles y permisos", "security"),
    ("clients.view", "Ver clientes", "clients"),
    ("clients.create", "Crear clientes", "clients"),
    ("clients.update", "Editar clientes", "clients"),
    ("vehicles.view", "Ver vehículos y activos", "vehicles"),
    ("vehicles.create", "Crear vehículos y activos", "vehicles"),
    ("vehicles.update", "Editar vehículos y activos", "vehicles"),
    ("receptions.view", "Ver recepciones", "receptions"),
    ("receptions.manage", "Administrar recepciones", "receptions"),
    ("work_orders.view", "Ver órdenes de trabajo", "work_orders"),
    ("work_orders.create", "Crear órdenes de trabajo", "work_orders"),
    ("work_orders.update", "Editar órdenes de trabajo", "work_orders"),
    ("work_orders.close", "Cerrar órdenes de trabajo", "work_orders"),
    ("inventory.view", "Ver inventario", "inventory"),
    ("inventory.manage", "Administrar inventario", "inventory"),
    ("maintenance.view", "Ver mantenimiento", "maintenance"),
    ("maintenance.manage", "Administrar mantenimiento", "maintenance"),
    ("reports.view", "Ver reportes", "reports"),
    ("settings.manage", "Administrar configuración", "settings"),
)

ROLE_PERMISSIONS = {
    "ADMIN": {row[0] for row in PERMISSION_ROWS},
    "SUPERVISOR": {
        "dashboard.view", "users.view", "clients.view", "clients.create", "clients.update",
        "vehicles.view", "vehicles.create", "vehicles.update", "receptions.view",
        "receptions.manage", "work_orders.view", "work_orders.create", "work_orders.update",
        "work_orders.close", "inventory.view", "maintenance.view", "maintenance.manage",
        "reports.view",
    },
    "MECHANIC": {"dashboard.view", "clients.view", "vehicles.view", "receptions.view", "work_orders.view", "work_orders.update", "inventory.view", "maintenance.view"},
    "WAREHOUSE": {"dashboard.view", "vehicles.view", "work_orders.view", "inventory.view", "inventory.manage", "maintenance.view"},
    "CLIENT": {"dashboard.view", "vehicles.view", "work_orders.view", "maintenance.view"},
}


def upgrade() -> None:
    op.create_table(
        "roles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(length=40), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_system", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("code"), sa.UniqueConstraint("name"),
    )
    op.create_index("ix_roles_code", "roles", ["code"])
    op.create_table(
        "permissions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(length=100), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("module", sa.String(length=60), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("code"),
    )
    op.create_index("ix_permissions_code", "permissions", ["code"])
    op.create_index("ix_permissions_module", "permissions", ["module"])
    op.create_table(
        "role_permissions",
        sa.Column("role_id", sa.Integer(), sa.ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("permission_id", sa.Integer(), sa.ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True),
    )

    connection = op.get_bind()
    roles = sa.table("roles", sa.column("code"), sa.column("name"), sa.column("description"))
    permissions = sa.table("permissions", sa.column("code"), sa.column("name"), sa.column("module"))
    connection.execute(roles.insert(), [{"code": c, "name": n, "description": d} for c, n, d in ROLE_ROWS])
    connection.execute(permissions.insert(), [{"code": c, "name": n, "module": m} for c, n, m in PERMISSION_ROWS])
    role_ids = dict(connection.execute(sa.text("SELECT code, id FROM roles")).all())
    permission_ids = dict(connection.execute(sa.text("SELECT code, id FROM permissions")).all())
    rp = sa.table("role_permissions", sa.column("role_id"), sa.column("permission_id"))
    rows = [
        {"role_id": role_ids[role_code], "permission_id": permission_ids[permission_code]}
        for role_code, codes in ROLE_PERMISSIONS.items() for permission_code in codes
    ]
    connection.execute(rp.insert(), rows)

    op.add_column("usuarios", sa.Column("role_id", sa.Integer(), nullable=True))
    op.create_index("ix_usuarios_role_id", "usuarios", ["role_id"])
    op.create_foreign_key("fk_usuarios_role_id_roles", "usuarios", "roles", ["role_id"], ["id"], ondelete="RESTRICT")
    connection.execute(sa.text("""
        UPDATE usuarios
        SET role_id = CASE
            WHEN lower(coalesce(rol, '')) IN ('administrador', 'admin') THEN :admin
            WHEN lower(coalesce(rol, '')) IN ('supervisor') THEN :supervisor
            WHEN lower(coalesce(rol, '')) IN ('bodega', 'warehouse') THEN :warehouse
            WHEN lower(coalesce(rol, '')) IN ('cliente', 'client') THEN :client
            ELSE :mechanic
        END
    """), {"admin": role_ids["ADMIN"], "supervisor": role_ids["SUPERVISOR"], "warehouse": role_ids["WAREHOUSE"], "client": role_ids["CLIENT"], "mechanic": role_ids["MECHANIC"]})
    op.alter_column("usuarios", "role_id", nullable=False)


def downgrade() -> None:
    op.drop_constraint("fk_usuarios_role_id_roles", "usuarios", type_="foreignkey")
    op.drop_index("ix_usuarios_role_id", table_name="usuarios")
    op.drop_column("usuarios", "role_id")
    op.drop_table("role_permissions")
    op.drop_index("ix_permissions_module", table_name="permissions")
    op.drop_index("ix_permissions_code", table_name="permissions")
    op.drop_table("permissions")
    op.drop_index("ix_roles_code", table_name="roles")
    op.drop_table("roles")
