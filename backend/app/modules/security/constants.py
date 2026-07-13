from enum import StrEnum


class RoleCode(StrEnum):
    ADMIN = "ADMIN"
    SUPERVISOR = "SUPERVISOR"
    MECANICO = "MECANICO"
    BODEGA = "BODEGA"
    CLIENTE = "CLIENTE"


class PermissionCode(StrEnum):
    DASHBOARD_VIEW = "dashboard.view"

    USERS_VIEW = "users.view"
    USERS_CREATE = "users.create"
    USERS_UPDATE = "users.update"
    USERS_DEACTIVATE = "users.deactivate"

    CLIENTS_VIEW = "clients.view"
    CLIENTS_CREATE = "clients.create"
    CLIENTS_UPDATE = "clients.update"
    CLIENTS_DEACTIVATE = "clients.deactivate"

    VEHICLES_VIEW = "vehicles.view"
    VEHICLES_CREATE = "vehicles.create"
    VEHICLES_UPDATE = "vehicles.update"
    VEHICLES_DEACTIVATE = "vehicles.deactivate"

    WORK_ORDERS_VIEW = "work_orders.view"
    WORK_ORDERS_CREATE = "work_orders.create"
    WORK_ORDERS_UPDATE = "work_orders.update"
    WORK_ORDERS_ASSIGN = "work_orders.assign"
    WORK_ORDERS_APPROVE = "work_orders.approve"
    WORK_ORDERS_CLOSE = "work_orders.close"

    INVENTORY_VIEW = "inventory.view"
    INVENTORY_CREATE = "inventory.create"
    INVENTORY_UPDATE = "inventory.update"
    INVENTORY_MOVE = "inventory.move"

    REPORTS_VIEW = "reports.view"
    SETTINGS_MANAGE = "settings.manage"
