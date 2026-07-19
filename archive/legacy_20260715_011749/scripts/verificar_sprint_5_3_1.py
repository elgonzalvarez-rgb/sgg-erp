import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import inspect, text


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = PROJECT_ROOT / "backend"
ENV_FILE = BACKEND_ROOT / ".env"

if not ENV_FILE.exists():
    raise SystemExit(f"[ERROR] No existe {ENV_FILE}")

load_dotenv(ENV_FILE, override=True)

if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

os.chdir(BACKEND_ROOT)

from app.database.database import engine  # noqa: E402
from app.modules.work_orders.repository import WorkOrderRepository  # noqa: E402
from app.modules.work_orders.schemas import WorkOrderDiagnosisUpdate  # noqa: E402


def main() -> None:
    print("=" * 68)
    print("SGG ERP - VERIFICACION SPRINT 5.3.1")
    print("=" * 68)

    payload = WorkOrderDiagnosisUpdate(
        diagnostico="  Diagnóstico de prueba  ",
        observaciones="   ",
    )

    if payload.diagnostico != "Diagnóstico de prueba":
        raise SystemExit("[ERROR] Falló normalización del diagnóstico")

    if payload.observaciones is not None:
        raise SystemExit("[ERROR] Falló normalización de observaciones")

    inspector = inspect(engine)
    tables = set(inspector.get_table_names())

    for table_name in ("ordenes_trabajo", "historial_ot", "usuarios", "roles"):
        if table_name not in tables:
            raise SystemExit(f"[ERROR] Falta tabla {table_name}")
        print(f"[OK] Tabla {table_name}")

    history_columns = {
        column["name"]
        for column in inspector.get_columns("historial_ot")
    }
    required_history = {
        "orden_id",
        "usuario_id",
        "accion",
        "estado_anterior",
        "estado_nuevo",
        "comentario",
        "fecha",
    }

    missing = sorted(required_history - history_columns)
    if missing:
        raise SystemExit(
            "[ERROR] historial_ot incompleto: " + ", ".join(missing)
        )

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
        mechanics = connection.scalar(
            text(
                """
                SELECT COUNT(*)
                FROM usuarios u
                JOIN roles r ON r.id = u.role_id
                WHERE u.activo = TRUE
                  AND r.active = TRUE
                  AND r.code = :role_code
                """
            ),
            {"role_code": WorkOrderRepository.MECHANIC_ROLE_CODE},
        )

    print("[OK] Conexión PostgreSQL")
    print(f"[OK] Mecánicos disponibles: {mechanics}")
    print("[OK] Esquema de historial compatible")
    print("[OK] Validadores de diagnóstico")
    print("")
    print("Sprint 5.3.1 verificado correctamente.")

    engine.dispose()


if __name__ == "__main__":
    main()
