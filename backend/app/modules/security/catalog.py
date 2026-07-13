from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PermissionDefinition:
    code: str
    name: str
    module: str


@dataclass(frozen=True, slots=True)
class RoleDefinition:
    code: str
    name: str
    description: str


ROLES: tuple[RoleDefinition, ...] = (
    RoleDefinition("ADMIN", "Administrador", "Acceso completo a la plataforma."),
    RoleDefinition("SUPERVISOR", "Supervisor", "Supervisa clientes, flota y operación del taller."),
    RoleDefinition("MECHANIC", "Mecánico", "Ejecuta trabajos y registra avances técnicos."),
    RoleDefinition("WAREHOUSE", "Bodega", "Administra inventario, movimientos y entregas."),
    RoleDefinition("CLIENT", "Cliente", "Accede exclusivamente a información propia en el portal."),
)

PERMISSIONS: tuple[PermissionDefinition, ...] = (
    PermissionDefinition("dashboard.view", "Ver dashboard", "dashboard"),
    PermissionDefinition("users.view", "Ver usuarios", "users"),
    PermissionDefinition("users.create", "Crear usuarios", "users"),
    PermissionDefinition("users.update", "Editar usuarios", "users"),
    PermissionDefinition("users.deactivate", "Activar o desactivar usuarios", "users"),
    PermissionDefinition("roles.view", "Ver roles y permisos", "security"),
    PermissionDefinition("roles.manage", "Administrar roles y permisos", "security"),
    PermissionDefinition("clients.view", "Ver clientes", "clients"),
    PermissionDefinition("clients.create", "Crear clientes", "clients"),
    PermissionDefinition("clients.update", "Editar clientes", "clients"),
    PermissionDefinition("vehicles.view", "Ver vehículos y activos", "vehicles"),
    PermissionDefinition("vehicles.create", "Crear vehículos y activos", "vehicles"),
    PermissionDefinition("vehicles.update", "Editar vehículos y activos", "vehicles"),
    PermissionDefinition("receptions.view", "Ver recepciones", "receptions"),
    PermissionDefinition("receptions.manage", "Administrar recepciones", "receptions"),
    PermissionDefinition("receptions.cancel", "Cancelar recepciones", "receptions"),
    PermissionDefinition("work_orders.view", "Ver órdenes de trabajo", "work_orders"),
    PermissionDefinition("work_orders.create", "Crear órdenes de trabajo", "work_orders"),
    PermissionDefinition("work_orders.update", "Editar órdenes de trabajo", "work_orders"),
    PermissionDefinition("work_orders.close", "Cerrar órdenes de trabajo", "work_orders"),
    PermissionDefinition("inventory.view", "Ver inventario", "inventory"),
    PermissionDefinition("inventory.manage", "Administrar inventario", "inventory"),
    PermissionDefinition("maintenance.view", "Ver mantenimiento", "maintenance"),
    PermissionDefinition("maintenance.manage", "Administrar mantenimiento", "maintenance"),
    PermissionDefinition("reports.view", "Ver reportes", "reports"),
    PermissionDefinition("settings.manage", "Administrar configuración", "settings"),
)

ROLE_PERMISSION_CODES: dict[str, set[str]] = {
    "ADMIN": {permission.code for permission in PERMISSIONS},
    "SUPERVISOR": {
        "dashboard.view", "users.view", "clients.view", "clients.create", "clients.update",
        "vehicles.view", "vehicles.create", "vehicles.update", "receptions.view",
        "receptions.manage", "receptions.cancel", "work_orders.view", "work_orders.create", "work_orders.update",
        "work_orders.close", "inventory.view", "maintenance.view", "maintenance.manage",
        "reports.view",
    },
    "MECHANIC": {
        "dashboard.view", "clients.view", "vehicles.view", "receptions.view",
        "work_orders.view", "work_orders.update", "inventory.view", "maintenance.view",
    },
    "WAREHOUSE": {
        "dashboard.view", "vehicles.view", "work_orders.view", "inventory.view",
        "inventory.manage", "maintenance.view",
    },
    "CLIENT": {
        "dashboard.view", "vehicles.view", "work_orders.view", "maintenance.view",
    },
}
