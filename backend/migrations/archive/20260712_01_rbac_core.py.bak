"""RBAC core: roles, permissions and user role relation.

Revision ID: 20260712_01
Revises:
Create Date: 2026-07-12
"""

from alembic import op
import sqlalchemy as sa

revision = "20260712_01"
down_revision = None
branch_labels = None
depends_on = None


PERMISSIONS = [
    ("dashboard.view", "Ver dashboard", "dashboard"),
    ("users.view", "Ver usuarios", "users"),
    ("users.create", "Crear usuarios", "users"),
    ("users.update", "Editar usuarios", "users"),
    ("users.deactivate", "Desactivar usuarios", "users"),
    ("clients.view", "Ver clientes", "clients"),
    ("clients.create", "Crear clientes", "clients"),
    ("clients.update", "Editar clientes", "clients"),
    ("clients.deactivate", "Desactivar clientes", "clients"),
    ("vehicles.view", "Ver vehículos", "vehicles"),
    ("vehicles.create", "Crear vehículos", "vehicles"),
    ("vehicles.update", "Editar vehículos", "vehicles"),
    ("vehicles.deactivate", "Desactivar vehículos", "vehicles"),
    ("work_orders.view", "Ver órdenes de trabajo", "work_orders"),
    ("work_orders.create", "Crear órdenes de trabajo", "work_orders"),
    ("work_orders.update", "Editar órdenes de trabajo", "work_orders"),
    ("work_orders.assign", "Asignar órdenes de trabajo", "work_orders"),
    ("work_orders.approve", "Aprobar órdenes de trabajo", "work_orders"),
    ("work_orders.close", "Cerrar órdenes de trabajo", "work_orders"),
    ("inventory.view", "Ver inventario", "inventory"),
    ("inventory.create", "Crear artículos", "inventory"),
    ("inventory.update", "Editar inventario", "inventory"),
    ("inventory.move", "Registrar movimientos", "inventory"),
    ("reports.view", "Ver reportes", "reports"),
    ("settings.manage", "Administrar configuración", "settings"),
]

ROLES = [
    ("ADMIN", "Administrador", "Acceso total al sistema"),
    ("SUPERVISOR", "Supervisor", "Supervisión operativa y reportes"),
    ("MECANICO", "Mecánico", "Ejecución de trabajos asignados"),
    ("BODEGA", "Bodega", "Inventario y movimientos"),
    ("CLIENTE", "Cliente", "Acceso al portal de cliente"),
]

ROLE_PERMISSION_MAP = {
    "ADMIN": [code for code, _, _ in PERMISSIONS],
    "SUPERVISOR": [
        "dashboard.view", "users.view", "clients.view", "clients.create",
        "clients.update", "vehicles.view", "vehicles.create", "vehicles.update",
        "work_orders.view", "work_orders.create", "work_orders.update",
        "work_orders.assign", "work_orders.approve", "work_orders.close",
        "inventory.view", "reports.view",
    ],
    "MECANICO": [
        "dashboard.view", "clients.view", "vehicles.view", "work_orders.view",
        "work_orders.update", "inventory.view",
    ],
    "BODEGA": [
        "dashboard.view", "inventory.view", "inventory.create",
        "inventory.update", "inventory.move", "work_orders.view",
    ],
    "CLIENTE": ["dashboard.view", "vehicles.view", "work_orders.view"],
}


def upgrade() -> None:
    op.create_table(
        "roles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(length=50), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_system", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("code", name="uq_roles_code"),
    )
    op.create_index("ix_roles_code", "roles", ["code"])

    op.create_table(
        "permissions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(length=120), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("module", sa.String(length=60), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("code", name="uq_permissions_code"),
    )
    op.create_index("ix_permissions_code", "permissions", ["code"])
    op.create_index("ix_permissions_module", "permissions", ["module"])

    op.create_table(
        "role_permissions",
        sa.Column("role_id", sa.Integer(), sa.ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("permission_id", sa.Integer(), sa.ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True),
    )

    op.add_column("usuarios", sa.Column("role_id", sa.Integer(), nullable=True))
    op.create_index("ix_usuarios_role_id", "usuarios", ["role_id"])
    op.create_foreign_key(
        "fk_usuarios_role_id_roles",
        "usuarios",
        "roles",
        ["role_id"],
        ["id"],
        ondelete="RESTRICT",
    )

    connection = op.get_bind()
    for code, name, description in ROLES:
        connection.execute(
            sa.text(
                "INSERT INTO roles (code, name, description, is_system, active) "
                "VALUES (:code, :name, :description, true, true)"
            ),
            {"code": code, "name": name, "description": description},
        )

    for code, name, module in PERMISSIONS:
        connection.execute(
            sa.text(
                "INSERT INTO permissions (code, name, module, active) "
                "VALUES (:code, :name, :module, true)"
            ),
            {"code": code, "name": name, "module": module},
        )

    for role_code, permission_codes in ROLE_PERMISSION_MAP.items():
        for permission_code in permission_codes:
            connection.execute(
                sa.text(
                    "INSERT INTO role_permissions (role_id, permission_id) "
                    "SELECT r.id, p.id FROM roles r, permissions p "
                    "WHERE r.code = :role_code AND p.code = :permission_code"
                ),
                {"role_code": role_code, "permission_code": permission_code},
            )

    connection.execute(
        sa.text(
            "UPDATE usuarios SET role_id = r.id FROM roles r "
            "WHERE r.code = CASE "
            "WHEN upper(usuarios.rol) IN ('ADMIN', 'ADMINISTRADOR') THEN 'ADMIN' "
            "WHEN upper(usuarios.rol) = 'SUPERVISOR' THEN 'SUPERVISOR' "
            "WHEN upper(usuarios.rol) IN ('BODEGA', 'BODEGUERO') THEN 'BODEGA' "
            "WHEN upper(usuarios.rol) = 'CLIENTE' THEN 'CLIENTE' "
            "ELSE 'MECANICO' END"
        )
    )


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
