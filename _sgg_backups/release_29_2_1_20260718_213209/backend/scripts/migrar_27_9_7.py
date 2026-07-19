import sys
from pathlib import Path

from sqlalchemy import text

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.database.database import engine


STATEMENTS = [
    """
    CREATE TABLE IF NOT EXISTS reception_photos (
        id SERIAL PRIMARY KEY,
        reception_id INTEGER NOT NULL REFERENCES receptions(id) ON DELETE CASCADE,
        filename VARCHAR(255) NOT NULL UNIQUE,
        original_name VARCHAR(255),
        content_type VARCHAR(100) NOT NULL,
        caption VARCHAR(500),
        created_by_id INTEGER REFERENCES usuarios(id) ON DELETE SET NULL,
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
    )
    """,
    "CREATE INDEX IF NOT EXISTS ix_reception_photos_reception_id ON reception_photos (reception_id)",
    """
    DELETE FROM role_permissions rp
    USING roles r, permissions p
    WHERE rp.role_id = r.id
      AND rp.permission_id = p.id
      AND r.code = 'MECHANIC'
      AND p.code NOT IN ('work_orders.view', 'work_orders.update', 'inventory.view')
    """,
    """
    INSERT INTO role_permissions (role_id, permission_id)
    SELECT r.id, p.id
    FROM roles r
    CROSS JOIN permissions p
    WHERE r.code = 'MECHANIC'
      AND p.code IN ('work_orders.view', 'work_orders.update', 'inventory.view')
    ON CONFLICT DO NOTHING
    """,
]


def main():
    with engine.begin() as connection:
        for statement in STATEMENTS:
            connection.execute(text(statement))
    print("Migracion 27.9.7 aplicada: espacio del mecanico y evidencia fotografica.")


if __name__ == "__main__":
    main()
