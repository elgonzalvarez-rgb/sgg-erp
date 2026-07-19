import sys
from pathlib import Path

from sqlalchemy import text

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.database.database import engine


def main():
    with engine.begin() as connection:
        connection.execute(text("""CREATE TABLE IF NOT EXISTS inventory_reservations (
            id SERIAL PRIMARY KEY,
            work_order_id INTEGER NOT NULL REFERENCES ordenes_trabajo(id) ON DELETE CASCADE,
            spare_part_id INTEGER NOT NULL REFERENCES repuestos(id) ON DELETE CASCADE,
            quantity DOUBLE PRECISION NOT NULL,
            status VARCHAR(20) NOT NULL DEFAULT 'RESERVED',
            created_by_id INTEGER REFERENCES usuarios(id),
            created_at TIMESTAMP NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMP NOT NULL DEFAULT NOW()
        )"""))
        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_inventory_reservations_work_order_id ON inventory_reservations(work_order_id)"))
        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_inventory_reservations_spare_part_id ON inventory_reservations(spare_part_id)"))
        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_inventory_reservations_status ON inventory_reservations(status)"))

        financial_columns = {
            "financiera_estado": "VARCHAR(30) NOT NULL DEFAULT 'PENDIENTE'",
            "monto_pagado": "DOUBLE PRECISION NOT NULL DEFAULT 0",
            "forma_pago": "VARCHAR(60)",
            "documento_pago": "VARCHAR(120)",
            "financiera_observaciones": "VARCHAR(2000)",
            "financiera_cerrada_en": "TIMESTAMP",
            "financiera_cerrada_por_id": "INTEGER REFERENCES usuarios(id)",
        }
        for name, definition in financial_columns.items():
            connection.execute(text(f"ALTER TABLE ordenes_trabajo ADD COLUMN IF NOT EXISTS {name} {definition}"))

        connection.execute(text("ALTER TABLE solicitudes_compra ADD COLUMN IF NOT EXISTS work_order_id INTEGER REFERENCES ordenes_trabajo(id) ON DELETE SET NULL"))
        connection.execute(text("ALTER TABLE solicitudes_compra ADD COLUMN IF NOT EXISTS inventory_reservation_id INTEGER REFERENCES inventory_reservations(id) ON DELETE SET NULL"))
        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_solicitudes_compra_work_order_id ON solicitudes_compra(work_order_id)"))
        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_solicitudes_compra_inventory_reservation_id ON solicitudes_compra(inventory_reservation_id)"))

        connection.execute(text("ALTER TABLE inventory_reservations DROP CONSTRAINT IF EXISTS uq_inventory_reservation_active"))
        connection.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS uq_inventory_reservation_reserved ON inventory_reservations(work_order_id, spare_part_id) WHERE status = 'RESERVED'"))
        connection.execute(text("UPDATE ordenes_trabajo SET financiera_estado='PENDIENTE' WHERE financiera_estado IS NULL"))
        connection.execute(text("UPDATE ordenes_trabajo SET monto_pagado=0 WHERE monto_pagado IS NULL"))

    print("Migracion 28.4 aplicada: cierre financiero y trazabilidad OT-inventario-compras.")


if __name__ == "__main__":
    main()
