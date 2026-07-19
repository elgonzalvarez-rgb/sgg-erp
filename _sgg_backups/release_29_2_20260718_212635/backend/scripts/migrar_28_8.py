import sys
from pathlib import Path

from sqlalchemy import text

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from app.database.database import engine


def main():
    columns = {
        "ubicacion_equipo": "VARCHAR(250)", "direccion_equipo": "VARCHAR(250)",
        "contacto_responsable": "VARCHAR(150)", "fecha_instalacion": "DATE",
        "fecha_ultima_visita": "DATE", "frecuencia_meses": "INTEGER NOT NULL DEFAULT 6",
        "proxima_visita": "DATE",
    }
    with engine.begin() as connection:
        for name, definition in columns.items():
            connection.execute(text(f"ALTER TABLE vehiculos ADD COLUMN IF NOT EXISTS {name} {definition}"))
        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_vehiculos_proxima_visita ON vehiculos(proxima_visita)"))
        connection.execute(text("UPDATE vehiculos SET frecuencia_meses=6 WHERE frecuencia_meses IS NULL OR frecuencia_meses < 1"))
    print("Migracion 28.8 aplicada: reportes ejecutivos y mantenimiento preventivo.")


if __name__ == "__main__":
    main()
