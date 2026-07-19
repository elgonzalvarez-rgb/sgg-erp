import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import inspect, text


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = PROJECT_ROOT / "backend"
ENV_FILE = BACKEND_ROOT / ".env"

if not ENV_FILE.exists():
    raise SystemExit(f"[ERROR] No existe el archivo {ENV_FILE}")

load_dotenv(ENV_FILE, override=True)

if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

os.chdir(BACKEND_ROOT)

from app.database.database import engine  # noqa: E402


def main() -> None:
    print("=" * 68)
    print("SGG ERP - REPARACION COMPATIBLE HISTORIAL OT")
    print("=" * 68)

    with engine.begin() as connection:
        connection.execute(
            text(
                """
                ALTER TABLE historial_ot
                ADD COLUMN IF NOT EXISTS estado_anterior VARCHAR(50);
                """
            )
        )
        connection.execute(
            text(
                """
                ALTER TABLE historial_ot
                ADD COLUMN IF NOT EXISTS estado_nuevo VARCHAR(50);
                """
            )
        )
        connection.execute(
            text(
                """
                ALTER TABLE historial_ot
                ADD COLUMN IF NOT EXISTS comentario TEXT;
                """
            )
        )

        columns = {
            row[0]
            for row in connection.execute(
                text(
                    """
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_schema = current_schema()
                      AND table_name = 'historial_ot';
                    """
                )
            )
        }

        legacy = {"campo", "valor_anterior", "valor_nuevo"}
        modern = {"estado_anterior", "estado_nuevo", "comentario"}

        if legacy.issubset(columns) and modern.issubset(columns):
            connection.execute(
                text(
                    """
                    UPDATE historial_ot
                    SET
                        estado_anterior = COALESCE(
                            estado_anterior,
                            CASE
                                WHEN LOWER(COALESCE(campo, '')) = 'estado'
                                THEN valor_anterior
                                ELSE NULL
                            END
                        ),
                        estado_nuevo = COALESCE(
                            estado_nuevo,
                            CASE
                                WHEN LOWER(COALESCE(campo, '')) = 'estado'
                                THEN valor_nuevo
                                ELSE NULL
                            END
                        ),
                        comentario = COALESCE(
                            comentario,
                            CASE
                                WHEN NULLIF(BTRIM(COALESCE(campo, '')), '') IS NULL
                                THEN NULL
                                ELSE CONCAT(
                                    campo,
                                    ': ',
                                    COALESCE(valor_anterior, '—'),
                                    ' → ',
                                    COALESCE(valor_nuevo, '—')
                                )
                            END
                        );
                    """
                )
            )

    inspector = inspect(engine)
    final_columns = {
        column["name"]
        for column in inspector.get_columns("historial_ot")
    }
    required = {
        "id",
        "orden_id",
        "usuario_id",
        "accion",
        "estado_anterior",
        "estado_nuevo",
        "comentario",
        "fecha",
    }
    missing = sorted(required - final_columns)

    if missing:
        raise SystemExit(
            "[ERROR] Faltan columnas después de reparar: "
            + ", ".join(missing)
        )

    for name in sorted(required):
        print(f"[OK] historial_ot.{name}")

    print("")
    print("Historial OT reparado correctamente.")
    engine.dispose()


if __name__ == "__main__":
    main()
