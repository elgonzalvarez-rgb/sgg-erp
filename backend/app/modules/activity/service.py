from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.correlation import get_correlation_id
from app.models.auditoria import Auditoria
from app.models.usuario import Usuario


class ActivityService:
    """Registra y consulta actividad operativa usando la tabla auditoria existente."""

    def __init__(self, db: Session):
        self.db = db

    def record(
        self,
        *,
        entity_type: str,
        entity_id: int,
        action: str,
        current_user: Usuario | None = None,
        description: str | None = None,
        details: dict[str, Any] | None = None,
        correlation_id: str | None = None,
    ) -> Auditoria:
        cid = correlation_id or get_correlation_id()
        payload = {
            "correlation_id": cid,
            "description": description,
            "details": details or {},
        }
        actor = "Sistema"
        if current_user is not None:
            actor = current_user.nombre or current_user.correo or f"Usuario {current_user.id}"

        item = Auditoria(
            tabla=entity_type[:100],
            registro_id=entity_id,
            accion=action[:30],
            usuario=actor[:150],
            descripcion=json.dumps(payload, ensure_ascii=False, default=str),
        )
        self.db.add(item)
        self.db.flush()
        return item

    def feed(
        self,
        *,
        limit: int = 25,
        offset: int = 0,
        entity_type: str | None = None,
        action: str | None = None,
    ) -> dict[str, Any]:
        conditions = []
        if entity_type:
            conditions.append(Auditoria.tabla == entity_type)
        if action:
            conditions.append(Auditoria.accion == action)

        query = select(Auditoria)
        count_query = select(func.count(Auditoria.id))
        if conditions:
            query = query.where(*conditions)
            count_query = count_query.where(*conditions)

        query = query.order_by(Auditoria.created_at.desc(), Auditoria.id.desc())
        query = query.offset(offset).limit(limit)
        rows = list(self.db.scalars(query).all())
        total = int(self.db.scalar(count_query) or 0)

        return {
            "items": [self._serialize(row) for row in rows],
            "total": total,
            "limit": limit,
            "offset": offset,
        }

    def summary(self) -> dict[str, Any]:
        today = datetime.now(timezone.utc).date()
        total = int(self.db.scalar(select(func.count(Auditoria.id))) or 0)
        today_count = int(
            self.db.scalar(
                select(func.count(Auditoria.id)).where(
                    func.date(Auditoria.created_at) == today
                )
            )
            or 0
        )

        action_rows = self.db.execute(
            select(Auditoria.accion, func.count(Auditoria.id))
            .group_by(Auditoria.accion)
            .order_by(func.count(Auditoria.id).desc())
        ).all()
        entity_rows = self.db.execute(
            select(Auditoria.tabla, func.count(Auditoria.id))
            .group_by(Auditoria.tabla)
            .order_by(func.count(Auditoria.id).desc())
        ).all()

        latest = self.db.scalar(
            select(Auditoria).order_by(Auditoria.created_at.desc(), Auditoria.id.desc()).limit(1)
        )
        latest_correlation_id = None
        if latest is not None:
            latest_correlation_id = self._payload(latest.descripcion).get("correlation_id")

        return {
            "total": total,
            "today": today_count,
            "by_action": {str(name): int(count) for name, count in action_rows},
            "by_entity": {str(name): int(count) for name, count in entity_rows},
            "latest_correlation_id": latest_correlation_id,
        }

    @classmethod
    def _serialize(cls, row: Auditoria) -> dict[str, Any]:
        payload = cls._payload(row.descripcion)
        description = payload.get("description")
        if description is None and row.descripcion and not payload:
            description = row.descripcion
        return {
            "id": row.id,
            "entity_type": row.tabla,
            "entity_id": row.registro_id,
            "action": row.accion,
            "actor": row.usuario,
            "description": description,
            "correlation_id": payload.get("correlation_id"),
            "details": payload.get("details") or {},
            "created_at": row.created_at,
        }

    @staticmethod
    def _payload(raw: str | None) -> dict[str, Any]:
        if not raw:
            return {}
        try:
            value = json.loads(raw)
        except (TypeError, ValueError, json.JSONDecodeError):
            return {}
        return value if isinstance(value, dict) else {}
