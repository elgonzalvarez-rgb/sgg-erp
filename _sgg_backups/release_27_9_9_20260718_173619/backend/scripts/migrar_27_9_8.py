import sys
from pathlib import Path

from sqlalchemy import text

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.database.database import engine


PERMISSIONS = {
    "dashboard.view": ("Ver dashboard", "dashboard"),
    "users.view": ("Ver usuarios", "users"),
    "users.create": ("Crear usuarios", "users"),
    "users.update": ("Editar usuarios", "users"),
    "users.deactivate": ("Activar o desactivar usuarios", "users"),
    "roles.view": ("Ver roles y permisos", "security"),
    "roles.manage": ("Administrar roles y permisos", "security"),
    "clients.view": ("Ver clientes", "clients"),
    "clients.create": ("Crear clientes", "clients"),
    "clients.update": ("Editar clientes", "clients"),
    "vehicles.view": ("Ver vehículos y activos", "vehicles"),
    "vehicles.create": ("Crear vehículos y activos", "vehicles"),
    "vehicles.update": ("Editar vehículos y activos", "vehicles"),
    "receptions.view": ("Ver recepciones", "receptions"),
    "receptions.manage": ("Administrar recepciones", "receptions"),
    "receptions.cancel": ("Cancelar recepciones", "receptions"),
    "work_orders.view": ("Ver órdenes de trabajo", "work_orders"),
    "work_orders.create": ("Crear órdenes de trabajo", "work_orders"),
    "work_orders.update": ("Editar órdenes de trabajo", "work_orders"),
    "work_orders.close": ("Cerrar órdenes de trabajo", "work_orders"),
    "quotes.manage": ("Gestionar cotizaciones", "quotes"),
    "inventory.view": ("Ver inventario", "inventory"),
    "inventory.manage": ("Administrar inventario", "inventory"),
    "purchasing.view": ("Ver compras", "purchasing"),
    "purchasing.manage": ("Administrar compras", "purchasing"),
    "finance.view": ("Ver finanzas", "finance"),
    "finance.manage": ("Administrar finanzas", "finance"),
    "maintenance.view": ("Ver mantenimiento", "maintenance"),
    "maintenance.manage": ("Administrar mantenimiento", "maintenance"),
    "reports.view": ("Ver reportes", "reports"),
    "settings.manage": ("Administrar configuración", "settings"),
}

SUPERVISOR = {
    "dashboard.view", "clients.view", "clients.create", "clients.update",
    "vehicles.view", "vehicles.create", "vehicles.update", "receptions.view",
    "receptions.manage", "receptions.cancel", "work_orders.view",
    "work_orders.create", "work_orders.update", "work_orders.close",
    "quotes.manage", "inventory.view", "maintenance.view",
    "maintenance.manage", "reports.view",
}
TECNICO = {"work_orders.view", "work_orders.update"}


def main():
    with engine.begin() as connection:
        # Conserva el id del rol existente para no romper usuarios ni auditoría.
        connection.execute(text("""
            UPDATE roles SET code='TECNICO', name='Técnico',
                description='Ejecuta únicamente trabajos disponibles o asignados.', active=TRUE
            WHERE code='MECHANIC' AND NOT EXISTS (SELECT 1 FROM roles WHERE code='TECNICO')
        """))
        connection.execute(text("""
            INSERT INTO roles (code, name, description, is_system, active)
            VALUES ('TECNICO', 'Técnico', 'Ejecuta únicamente trabajos disponibles o asignados.', TRUE, TRUE)
            ON CONFLICT (code) DO UPDATE SET name=EXCLUDED.name, description=EXCLUDED.description, active=TRUE
        """))
        connection.execute(text("""
            UPDATE usuarios SET role_id=(SELECT id FROM roles WHERE code='TECNICO'), rol='Técnico'
            WHERE role_id IN (SELECT id FROM roles WHERE code='MECHANIC') OR UPPER(COALESCE(rol,'')) IN ('MECÁNICO','MECANICO','TECNICO','TÉCNICO')
        """))
        connection.execute(text("UPDATE roles SET active=FALSE WHERE code IN ('MECHANIC','WAREHOUSE','CLIENT')"))
        connection.execute(text("UPDATE roles SET name='Supervisor', active=TRUE WHERE code='SUPERVISOR'"))
        connection.execute(text("UPDATE roles SET name='Administrador', active=TRUE WHERE code='ADMIN'"))

        for code, (name, module) in PERMISSIONS.items():
            connection.execute(text("""
                INSERT INTO permissions (code, name, module)
                VALUES (:code, :name, :module)
                ON CONFLICT (code) DO UPDATE SET name=EXCLUDED.name, module=EXCLUDED.module
            """), {"code": code, "name": name, "module": module})

        connection.execute(text("""
            DELETE FROM role_permissions
            WHERE role_id IN (SELECT id FROM roles WHERE code IN ('ADMIN','SUPERVISOR','TECNICO'))
        """))
        connection.execute(text("""
            INSERT INTO role_permissions (role_id, permission_id)
            SELECT r.id, p.id FROM roles r CROSS JOIN permissions p WHERE r.code='ADMIN'
            ON CONFLICT DO NOTHING
        """))
        for role, codes in (("SUPERVISOR", SUPERVISOR), ("TECNICO", TECNICO)):
            connection.execute(text("""
                INSERT INTO role_permissions (role_id, permission_id)
                SELECT r.id, p.id FROM roles r JOIN permissions p ON p.code = ANY(:codes)
                WHERE r.code=:role ON CONFLICT DO NOTHING
            """), {"role": role, "codes": sorted(codes)})

    print("Migracion 27.9.8 aplicada: ADMIN, SUPERVISOR y TECNICO consolidados.")


if __name__ == "__main__":
    main()
