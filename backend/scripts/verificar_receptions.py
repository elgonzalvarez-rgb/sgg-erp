import sys
from pathlib import Path

from sqlalchemy import inspect, text

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.database.database import engine


REQUIRED_TABLES = {"receptions", "reception_checklist_items", "reception_accessories"}


def main() -> None:
    inspector = inspect(engine)
    tables = set(inspector.get_table_names())
    missing = sorted(REQUIRED_TABLES - tables)
    if missing:
        raise SystemExit(f"[ERROR] Faltan tablas: {', '.join(missing)}")
    with engine.connect() as connection:
        reception_seq = connection.execute(text("SELECT last_value FROM sgg_reception_number_seq")).scalar_one()
        work_order_seq = connection.execute(text("SELECT last_value FROM sgg_work_order_number_seq")).scalar_one()
    print("========================================")
    print("SGG ERP - VERIFICACION SPRINT 4.1")
    print("========================================")
    print("[OK] receptions")
    print("[OK] reception_checklist_items")
    print("[OK] reception_accessories")
    print(f"[OK] Secuencia recepción: {reception_seq}")
    print(f"[OK] Secuencia OT: {work_order_seq}")
    print("Sprint 4.1 verificado correctamente.")


if __name__ == "__main__":
    main()
