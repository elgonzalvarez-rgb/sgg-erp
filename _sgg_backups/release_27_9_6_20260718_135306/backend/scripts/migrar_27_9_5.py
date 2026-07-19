import sys
from pathlib import Path

from sqlalchemy import text

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.database.database import engine


STATEMENTS = [
    # Las centrales pueden no informar año de fabricación. El modelo actual ya
    # permite NULL, pero instalaciones antiguas conservan la restricción NOT NULL.
    "ALTER TABLE vehiculos ALTER COLUMN anio DROP NOT NULL",
    "ALTER TABLE vehiculos ADD COLUMN IF NOT EXISTS ubicacion_equipo VARCHAR(250)",
    "ALTER TABLE vehiculos ADD COLUMN IF NOT EXISTS direccion_equipo VARCHAR(250)",
    "ALTER TABLE vehiculos ADD COLUMN IF NOT EXISTS contacto_responsable VARCHAR(150)",
    "ALTER TABLE vehiculos ADD COLUMN IF NOT EXISTS fecha_instalacion DATE",
    "ALTER TABLE vehiculos ADD COLUMN IF NOT EXISTS fecha_ultima_visita DATE",
    "ALTER TABLE vehiculos ADD COLUMN IF NOT EXISTS frecuencia_meses INTEGER NOT NULL DEFAULT 6",
    "ALTER TABLE vehiculos ADD COLUMN IF NOT EXISTS proxima_visita DATE",
    "CREATE INDEX IF NOT EXISTS ix_vehiculos_proxima_visita ON vehiculos (proxima_visita)",
    "UPDATE vehiculos SET frecuencia_meses = 6 WHERE tipo_vehiculo = 'CENTRAL_HIDRAULICA'",
    """
    UPDATE vehiculos
    SET proxima_visita = (COALESCE(fecha_ultima_visita, fecha_instalacion) + INTERVAL '6 months')::date
    WHERE tipo_vehiculo = 'CENTRAL_HIDRAULICA'
      AND COALESCE(fecha_ultima_visita, fecha_instalacion) IS NOT NULL
      AND proxima_visita IS NULL
    """,
]


def main():
    with engine.begin() as connection:
        for statement in STATEMENTS:
            connection.execute(text(statement))
    print("Migracion 27.9.5 aplicada correctamente.")


if __name__ == "__main__":
    main()
