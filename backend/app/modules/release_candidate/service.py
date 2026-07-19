from __future__ import annotations

import os
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session


class ReleaseCandidateService:
    REQUIRED_TABLE_GROUPS = {
        "clientes": ("clientes",),
        "vehiculos": ("vehiculos",),
        "ordenes_trabajo": ("ordenes_trabajo", "ordenes", "work_orders"),
        "inventario": ("repuestos", "inventario", "inventory_items"),
        "usuarios": ("usuarios", "users"),
    }

    def __init__(self, db: Session):
        self.db = db
        self.inspector = inspect(db.get_bind())

    def _database_ok(self) -> tuple[bool, str]:
        try:
            version = self.db.execute(text("SELECT version()")).scalar()
            return True, str(version or "PostgreSQL conectado")
        except Exception as exc:
            self.db.rollback()
            return False, str(exc)

    def status(self) -> dict:
        db_ok, db_detail = self._database_ok()
        tables = set(self.inspector.get_table_names()) if db_ok else set()
        components = []
        warnings = []

        for logical_name, candidates in self.REQUIRED_TABLE_GROUPS.items():
            matched = next((name for name in candidates if name in tables), None)
            if matched:
                components.append(
                    {
                        "name": logical_name,
                        "status": "ready",
                        "detail": f"Tabla detectada: {matched}",
                    }
                )
            else:
                components.append(
                    {
                        "name": logical_name,
                        "status": "warning",
                        "detail": "No se detectó una tabla compatible",
                    }
                )
                warnings.append(f"Revisar estructura del módulo: {logical_name}")

        environment = os.getenv("ENVIRONMENT", os.getenv("APP_ENV", "development"))

        return {
            "release": "SGG ERP v1.0 RC",
            "environment": environment,
            "database": "connected" if db_ok else "disconnected",
            "api": "online",
            "components": components,
            "warnings": warnings,
        }
