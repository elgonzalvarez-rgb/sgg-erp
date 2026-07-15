import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import inspect, text


ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
load_dotenv(BACKEND / ".env", override=True)

if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

os.chdir(BACKEND)

from app.database.database import engine  # noqa: E402


def main() -> None:
    print("=" * 68)
    print("SGG ERP - VERIFICACION RELEASE 5.4.1")
    print("=" * 68)

    inspector = inspect(engine)
    tables = set(inspector.get_table_names())

    for table in ("cotizaciones", "cotizacion_items", "ordenes_trabajo"):
        if table not in tables:
            raise SystemExit(f"[ERROR] Falta tabla {table}")
        print(f"[OK] Tabla {table}")

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
        count = connection.scalar(text("SELECT COUNT(*) FROM cotizaciones"))

    print("[OK] Conexión PostgreSQL")
    print(f"[OK] Cotizaciones existentes: {count}")
    print("")
    print("Release 5.4.1 verificada correctamente.")
    engine.dispose()


if __name__ == "__main__":
    main()
