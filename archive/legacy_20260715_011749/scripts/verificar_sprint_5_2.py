import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import inspect, text

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
load_dotenv(BACKEND / ".env", override=True)
os.chdir(BACKEND)
sys.path.insert(0, str(BACKEND))

from app.database.database import engine  # noqa: E402


def main() -> None:
    inspector = inspect(engine)
    required = {"ordenes_trabajo", "mano_obra_ot", "repuestos_ot", "historial_ot"}
    missing = required - set(inspector.get_table_names())
    if missing:
        raise SystemExit(f"[ERROR] Faltan tablas: {', '.join(sorted(missing))}")
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
        orders = connection.scalar(text("SELECT COUNT(*) FROM ordenes_trabajo"))
    print("=" * 58)
    print("SGG ERP - VERIFICACION SPRINT 5.2")
    print("=" * 58)
    for table in sorted(required):
        print(f"[OK] {table}")
    print(f"[OK] Ordenes existentes: {orders}")
    print("Sprint 5.2 verificado correctamente.")


if __name__ == "__main__":
    main()
