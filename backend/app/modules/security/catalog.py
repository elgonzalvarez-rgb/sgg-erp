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
    RoleDefinition("SUPERVISOR", "Supervisor", "Coordina recepciones, asignaciones y cierres técnicos."),
    RoleDefinition("TECNICO", "Técnico", "Ejecuta únicamente trabajos disponibles o asignados."),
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
    PermissionDefinition("receptions.create", "Crear intervención técnica", "receptions"),
    PermissionDefinition("receptions.manage", "Administrar recepciones", "receptions"),
    PermissionDefinition("receptions.cancel", "Cancelar recepciones", "receptions"),
    PermissionDefinition("work_orders.view", "Ver órdenes de trabajo", "work_orders"),
    PermissionDefinition("work_orders.create", "Crear órdenes de trabajo", "work_orders"),
    PermissionDefinition("work_orders.update", "Editar órdenes de trabajo", "work_orders"),
    PermissionDefinition("work_orders.close", "Cerrar órdenes de trabajo", "work_orders"),
    PermissionDefinition("quotes.manage", "Gestionar cotizaciones", "quotes"),
    PermissionDefinition("inventory.view", "Ver inventario", "inventory"),
    PermissionDefinition("inventory.manage", "Administrar inventario", "inventory"),
    PermissionDefinition("purchasing.view", "Ver compras", "purchasing"),
    PermissionDefinition("purchasing.manage", "Administrar compras", "purchasing"),
    PermissionDefinition("finance.view", "Ver finanzas", "finance"),
    PermissionDefinition("finance.manage", "Administrar finanzas", "finance"),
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
        "reports.view", "quotes.manage",
        "finance.view", "finance.manage",
    },
    "TECNICO": {
        "clients.view", "vehicles.view", "receptions.create",
        "work_orders.view", "work_orders.update",
    },
}
