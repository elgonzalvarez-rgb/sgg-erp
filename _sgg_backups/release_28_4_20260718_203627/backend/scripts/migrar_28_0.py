import sys
from pathlib import Path
from sqlalchemy import text

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))
from app.database.database import engine

COLUMNS = {
    "cierre_checklist": "VARCHAR(4000)", "cierre_resultado": "VARCHAR(60)",
    "cierre_trabajo_realizado": "VARCHAR(4000)", "cierre_recomendaciones": "VARCHAR(4000)",
    "cierre_pendientes": "VARCHAR(4000)", "cierre_recibido_por": "VARCHAR(200)",
    "cierre_estado": "VARCHAR(30) NOT NULL DEFAULT 'BORRADOR'", "cierre_enviado_en": "TIMESTAMP",
    "cierre_revisado_en": "TIMESTAMP", "cierre_revisado_por_id": "INTEGER REFERENCES usuarios(id)",
    "cierre_comentario_supervisor": "VARCHAR(2000)",
}

def main():
    with engine.begin() as connection:
        for name, definition in COLUMNS.items():
            connection.execute(text(f"ALTER TABLE ordenes_trabajo ADD COLUMN IF NOT EXISTS {name} {definition}"))
        connection.execute(text("ALTER TABLE reception_photos ADD COLUMN IF NOT EXISTS stage VARCHAR(20) NOT NULL DEFAULT 'INICIAL'"))
        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_reception_photos_stage ON reception_photos(stage)"))
    print("Migracion 28.0 aplicada: cierre tecnico, revision, bloqueo y evidencia final.")

if __name__ == "__main__":
    main()
