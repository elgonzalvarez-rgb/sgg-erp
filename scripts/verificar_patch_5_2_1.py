import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import inspect, text


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = PROJECT_ROOT / "backend"
load_dotenv(BACKEND_ROOT / ".env", override=True)

if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

os.chdir(BACKEND_ROOT)

from app.database.database import engine  # noqa: E402


REQUIRED_HISTORY = {
    "id",
    "orden_id",
    "usuario_id",
    "accion",
    "estado_anterior",
    "estado_nuevo",
    "comentario",
    "fecha",
}

REQUIRED_OT = {
    "id",
    "numero_ot",
    "cliente_id",
    "vehiculo_id",
    "estado",
    "descripcion",
    "diagnostico",
    "subtotal",
    "iva",
    "descuento",
    "total",
}


def main() -> None:
    print("=" * 68)
    print("SGG ERP - VERIFICACION PATCH INTEGRAL 5.2.1")
    print("=" * 68)

    inspector = inspect(engine)
    tables = set(inspector.get_table_names())

    required_tables = {
        "historial_ot",
        "ordenes_trabajo",
        "mano_obra_ot",
        "repuestos_ot",
    }
    missing_tables = sorted(required_tables - tables)
    if missing_tables:
        raise SystemExit(
            "[ERROR] Faltan tablas: " + ", ".join(missing_tables)
        )

    history_columns = {
        column["name"]
        for column in inspector.get_columns("historial_ot")
    }
    missing_history = sorted(REQUIRED_HISTORY - history_columns)
    if missing_history:
        raise SystemExit(
            "[ERROR] historial_ot incompleto: "
            + ", ".join(missing_history)
        )

    ot_columns = {
        column["name"]
        for column in inspector.get_columns("ordenes_trabajo")
    }
    missing_ot = sorted(REQUIRED_OT - ot_columns)
    if missing_ot:
        raise SystemExit(
            "[ERROR] ordenes_trabajo incompleta: "
            + ", ".join(missing_ot)
        )

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
        ot_count = connection.scalar(
            text("SELECT COUNT(*) FROM ordenes_trabajo")
        )
        history_count = connection.scalar(
            text("SELECT COUNT(*) FROM historial_ot")
        )

    print("[OK] Conexión PostgreSQL")
    print(f"[OK] Órdenes existentes: {ot_count}")
    print(f"[OK] Eventos de historial: {history_count}")
    print("[OK] Esquema Work Orders 5.2.1")
    print("")
    print("Patch integral 5.2.1 verificado correctamente.")
    engine.dispose()


if __name__ == "__main__":
    main()
