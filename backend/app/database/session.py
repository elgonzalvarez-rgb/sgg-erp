"""Compatibilidad temporal. Usar app.database.database en código nuevo."""

from app.database.database import Base, SessionLocal, engine, get_db

__all__ = ["Base", "SessionLocal", "engine", "get_db"]
