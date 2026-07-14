import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import inspect, text
from sqlalchemy.exc import SQLAlchemyError


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = PROJECT_ROOT / "backend"
ENV_FILE = BACKEND_ROOT / ".env"

if not ENV_FILE.exists():
    raise SystemExit(
        f"[ERROR] No se encontró el archivo de configuración: {ENV_FILE}"
    )

# Cargar el .env real del backend antes de importar cualquier módulo de app.
load_dotenv(
    dotenv_path=ENV_FILE,
    override=True,
)

# Asegurar que los imports relativos del backend funcionen correctamente.
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

# Algunos módulos antiguos buscan el .env según el directorio actual.
os.chdir(BACKEND_ROOT)

from app.database.database import engine  # noqa: E402


REQUIRED_TABLES = {
    "clientes",
    "historial_ot",
    "ordenes_trabajo",
    "usuarios",
    "vehiculos",
}

REQUIRED_WORK_ORDER_COLUMNS = {
    "id",
    "numero_ot",
    "cliente_id",
    "vehiculo_id",
    "mecanico_id",
    "estado",
    "prioridad",
    "descripcion",
    "diagnostico",
    "observaciones",
    "subtotal",
    "iva",
    "descuento",
    "total",
    "created_at",
    "updated_at",
}


def masked_connection_info() -> str:
    host = os.getenv("DB_HOST", "no definido")
    port = os.getenv("DB_PORT", "no definido")
    database = os.getenv("DB_NAME", "no definido")
    user = os.getenv("DB_USER", "no definido")

    return (
        f"host={host} port={port} "
        f"database={database} user={user}"
    )


def main() -> None:
    print("=" * 60)
    print("SGG ERP - VERIFICACIÓN SPRINT 5.1")
    print("=" * 60)
    print(f"Archivo .env: {ENV_FILE}")
    print(f"Conexión: {masked_connection_info()}")
    print("")

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        print("[OK] Conexión con PostgreSQL")

        inspector = inspect(engine)
        existing_tables = set(inspector.get_table_names())

        missing_tables = sorted(
            REQUIRED_TABLES - existing_tables
        )

        if missing_tables:
            print(
                "[ERROR] Faltan tablas:",
                ", ".join(missing_tables),
            )
            raise SystemExit(1)

        for table_name in sorted(REQUIRED_TABLES):
            print(f"[OK] Tabla {table_name}")

        work_order_columns = {
            column["name"]
            for column in inspector.get_columns(
                "ordenes_trabajo"
            )
        }

        missing_columns = sorted(
            REQUIRED_WORK_ORDER_COLUMNS
            - work_order_columns
        )

        if missing_columns:
            print(
                "[ERROR] Faltan columnas en ordenes_trabajo:",
                ", ".join(missing_columns),
            )
            raise SystemExit(1)

        print("[OK] Columnas de ordenes_trabajo")

        with engine.connect() as connection:
            work_order_count = connection.scalar(
                text(
                    "SELECT COUNT(*) "
                    "FROM ordenes_trabajo"
                )
            )

            user_count = connection.scalar(
                text(
                    "SELECT COUNT(*) "
                    "FROM usuarios"
                )
            )

        print(
            f"[OK] Órdenes existentes: "
            f"{work_order_count}"
        )
        print(
            f"[OK] Usuarios existentes: "
            f"{user_count}"
        )

        print("")
        print("Sprint 5.1 verificado correctamente.")

    except SQLAlchemyError as exc:
        print("")
        print("[ERROR] No fue posible conectar con PostgreSQL.")
        print(f"Configuración usada: {masked_connection_info()}")
        print(exc)
        raise SystemExit(1) from exc

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()