import sys
from pathlib import Path

from sqlalchemy import text

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from app.database.database import engine


def main():
    with engine.begin() as connection:
        connection.execute(text("ALTER TABLE ordenes_trabajo ADD COLUMN IF NOT EXISTS costo_mano_obra_real DOUBLE PRECISION NOT NULL DEFAULT 0"))
        connection.execute(text("ALTER TABLE ordenes_trabajo ADD COLUMN IF NOT EXISTS otros_costos_reales DOUBLE PRECISION NOT NULL DEFAULT 0"))
        connection.execute(text("UPDATE ordenes_trabajo SET costo_mano_obra_real=0 WHERE costo_mano_obra_real IS NULL"))
        connection.execute(text("UPDATE ordenes_trabajo SET otros_costos_reales=0 WHERE otros_costos_reales IS NULL"))
    print("Migracion 28.6 aplicada: rentabilidad real y portal seguro del cliente.")


if __name__ == "__main__":
    main()
