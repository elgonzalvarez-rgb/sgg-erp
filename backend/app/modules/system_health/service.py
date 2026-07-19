from __future__ import annotations

import os
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session


class SystemHealthService:
    EXPECTED_COLUMNS = {
        "clientes": {"id", "nombre"},
        "vehiculos": {"id"},
        "ordenes_trabajo": {"id"},
        "historial_ot": {"id"},
    }

    OPTIONAL_RISK_COLUMNS = {
        "clientes": {"rut"},
        "ordenes_trabajo": {"subtotal", "iva", "descuento", "total", "created_at", "updated_at"},
        "historial_ot": {"estado_anterior", "estado_nuevo", "comentario", "fecha"},
    }

    def __init__(self, db: Session):
        self.db = db
        self.bind = db.get_bind()
        self.inspector = inspect(self.bind)

    def _tables(self) -> set[str]:
        try:
            return set(self.inspector.get_table_names())
        except Exception:
            return set()

    def _columns(self, table: str) -> set[str]:
        try:
            return {column["name"] for column in self.inspector.get_columns(table)}
        except Exception:
            return set()

    def _database_check(self) -> tuple[bool, str]:
        try:
            version = self.db.execute(text("SELECT version()")).scalar()
            return True, str(version or "PostgreSQL conectado")
        except Exception as exc:
            self.db.rollback()
            return False, str(exc)

    def build(self) -> dict:
        checks = []
        recommendations = []
        database_ok, database_detail = self._database_check()
        tables = self._tables() if database_ok else set()

        checks.append({
            "key": "database",
            "status": "ok" if database_ok else "error",
            "detail": database_detail,
            "severity": "info" if database_ok else "critical",
        })

        for table, required in self.EXPECTED_COLUMNS.items():
            if table not in tables:
                checks.append({
                    "key": f"table:{table}",
                    "status": "warning",
                    "detail": f"No se encontró la tabla {table}.",
                    "severity": "warning",
                })
                recommendations.append(f"Revisar migraciones o nombre de tabla para {table}.")
                continue

            columns = self._columns(table)
            missing_required = sorted(required - columns)
            if missing_required:
                checks.append({
                    "key": f"columns:{table}",
                    "status": "error",
                    "detail": f"Faltan columnas obligatorias: {', '.join(missing_required)}",
                    "severity": "critical",
                })
                recommendations.append(
                    f"Corregir la estructura de {table} antes de usar el módulo asociado."
                )
            else:
                checks.append({
                    "key": f"columns:{table}",
                    "status": "ok",
                    "detail": "Estructura mínima disponible.",
                    "severity": "info",
                })

            optional = self.OPTIONAL_RISK_COLUMNS.get(table, set())
            missing_optional = sorted(optional - columns)
            if missing_optional:
                checks.append({
                    "key": f"compatibility:{table}",
                    "status": "warning",
                    "detail": f"Columnas de compatibilidad ausentes: {', '.join(missing_optional)}",
                    "severity": "warning",
                })
                recommendations.append(
                    f"Evitar consultas ORM que carguen automáticamente columnas ausentes de {table}."
                )

        environment = os.getenv("ENVIRONMENT", os.getenv("APP_ENV", "development"))
        return {
            "product": "SGG ERP",
            "release": "v1.0 RC1",
            "environment": environment,
            "api_status": "online",
            "database_status": "connected" if database_ok else "disconnected",
            "checks": checks,
            "recommendations": list(dict.fromkeys(recommendations)),
        }

    def pro_readiness(self) -> dict:
        from app.modules.commercial_experience.service import CommercialExperienceService
        subscription = CommercialExperienceService(self.db).subscription()
        environment = os.getenv("ENVIRONMENT", os.getenv("APP_ENV", "development")).lower()
        secret = os.getenv("SECRET_KEY", "")
        backup_dir = os.getenv("SGG_BACKUP_DIR", "")
        checks = [
            {"key": "database", "label": "PostgreSQL conectado", "ok": self._database_check()[0], "critical": True},
            {"key": "subscription", "label": f"Suscripción {subscription['plan_name']} {subscription['status']}", "ok": subscription["status"] in {"ACTIVO", "PILOTO"}, "critical": True},
            {"key": "capacity", "label": f"Usuarios {subscription['active_users']} de {subscription['max_users']}", "ok": subscription["active_users"] <= subscription["max_users"], "critical": True},
            {"key": "secret", "label": "Clave criptográfica configurada", "ok": len(secret) >= 32 and secret.lower() not in {"changeme", "secret"}, "critical": True},
            {"key": "environment", "label": f"Entorno: {environment}", "ok": environment in {"production", "pilot"}, "critical": False},
            {"key": "backup", "label": "Destino externo de respaldos configurado", "ok": bool(backup_dir and os.path.isdir(backup_dir)), "critical": False},
        ]
        weighted = sum(20 if item["critical"] else 10 for item in checks)
        achieved = sum((20 if item["critical"] else 10) for item in checks if item["ok"])
        score = round(100 * achieved / weighted) if weighted else 0
        return {"release": "29.0 Pro RC", "score": score, "ready_for_pilot": all(item["ok"] for item in checks if item["critical"]), "checks": checks, "subscription": subscription}
