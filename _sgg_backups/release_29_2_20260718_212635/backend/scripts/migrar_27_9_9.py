import sys
from pathlib import Path

from sqlalchemy import text

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.database.database import engine


def main():
    with engine.begin() as connection:
        connection.execute(text("""
            INSERT INTO permissions (code, name, module)
            VALUES ('receptions.create', 'Crear intervención técnica', 'receptions')
            ON CONFLICT (code) DO UPDATE SET name=EXCLUDED.name, module=EXCLUDED.module
        """))
        connection.execute(text("""
            INSERT INTO role_permissions (role_id, permission_id)
            SELECT r.id, p.id FROM roles r CROSS JOIN permissions p
            WHERE r.code='TECNICO'
              AND p.code IN ('clients.view','vehicles.view','receptions.create','work_orders.view','work_orders.update')
            ON CONFLICT DO NOTHING
        """))
        connection.execute(text("""
            INSERT INTO role_permissions (role_id, permission_id)
            SELECT r.id, p.id FROM roles r CROSS JOIN permissions p
            WHERE r.code='ADMIN' AND p.code='receptions.create'
            ON CONFLICT DO NOTHING
        """))
    print("Migracion 27.9.9 aplicada: Recepcion inteligente e inicio tecnico automatico.")


if __name__ == "__main__":
    main()
