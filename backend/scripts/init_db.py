"""Inicialización controlada para instalaciones nuevas.

Uso: python scripts/init_db.py
Después de crear la migración inicial, preferir siempre: alembic upgrade head.
"""
from app.database.database import Base, engine
import app.models  # noqa: F401

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    print("Base de datos inicializada correctamente.")
