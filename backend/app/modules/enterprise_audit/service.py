from __future__ import annotations

import json
from typing import Any

from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.models.auditoria import Auditoria


WORK_ORDER_TRANSITIONS: dict[str, tuple[str, ...]] = {
    "BORRADOR": ("RECIBIDA", "CANCELADA"),
    "RECIBIDA": ("DIAGNOSTICO", "CANCELADA"),
    "DIAGNOSTICO": ("COTIZACION", "CANCELADA"),
    "COTIZACION": ("APROBADA", "RECHAZADA", "CANCELADA"),
    "APROBADA": ("EN_PROCESO", "CANCELADA"),
    "EN_PROCESO": ("PAUSADA", "CONTROL_CALIDAD", "CANCELADA"),
    "PAUSADA": ("EN_PROCESO", "CANCELADA"),
    "CONTROL_CALIDAD": ("TERMINADA", "EN_PROCESO"),
    "TERMINADA": ("ENTREGADA",),
    "ENTREGADA": ("CERRADA",),
    "RECHAZADA": (),
    "CANCELADA": (),
    "CERRADA": (),
}


def normalize_state(value: str) -> str:
    return value.strip().upper().replace(" ", "_")


class EnterpriseAuditService:
    def __init__(self, db: Session):
        self.db = db

    def validate_transition(self, current_state: str, target_state: str) -> dict[str, Any]:
        current = normalize_state(current_state)
        target = normalize_state(target_state)
        allowed = list(WORK_ORDER_TRANSITIONS.get(current, ()))
        valid = target in allowed
        return {
            "valid": valid,
            "current_state": current,
            "target_state": target,
            "allowed_targets": allowed,
            "message": (
                "Transición permitida."
                if valid
                else f"No se permite cambiar de {current} a {target}."
            ),
        }

    def record(
        self,
        *,
        entity: str,
        entity_id: int,
        action: str,
        actor: str,
        description: str | None = None,
        details: dict[str, Any] | None = None,
        commit: bool = True,
    ) -> Auditoria:
        payload = {
            "description": description,
            "details": details or {},
        }
        item = Auditoria(
            tabla=entity,
            registro_id=entity_id,
            accion=action.upper(),
            usuario=actor or "Sistema",
            descripcion=json.dumps(payload, ensure_ascii=False, default=str),
        )
        self.db.add(item)
        if commit:
            self.db.commit()
            self.db.refresh(item)
        else:
            self.db.flush()
        return item

    def recent(self, *, limit: int = 50, entity: str | None = None) -> list[dict[str, Any]]:
        query = self.db.query(Auditoria)
        if entity:
            query = query.filter(Auditoria.tabla == entity)
        rows = query.order_by(desc(Auditoria.created_at), desc(Auditoria.id)).limit(limit).all()
        return [self._serialize(row) for row in rows]

    @staticmethod
    def _serialize(row: Auditoria) -> dict[str, Any]:
        description = row.descripcion
        details: dict[str, Any] = {}
        try:
            parsed = json.loads(row.descripcion or "{}")
            if isinstance(parsed, dict):
                description = parsed.get("description")
                details = parsed.get("details") or {}
        except (TypeError, ValueError, json.JSONDecodeError):
            pass
        return {
            "id": row.id,
            "entity": row.tabla,
            "entity_id": row.registro_id,
            "action": row.accion,
            "actor": row.usuario,
            "description": description,
            "details": details,
            "created_at": row.created_at,
        }
