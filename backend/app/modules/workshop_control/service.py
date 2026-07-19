from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import unicodedata

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException
from app.models.orden_trabajo import OrdenTrabajo
from app.models.usuario import Usuario
from app.modules.scheduling.models import (
    ScheduleEvent,
    ScheduleEventHistory,
    WorkshopResource,
)


EXECUTION_STATES = {
    "EN EJECUCION",
    "EN REPARACION",
}
FINAL_STATES = {
    "CERRADA",
    "CERRADO",
    "COMPLETADA",
    "COMPLETADO",
    "ENTREGADA",
    "ENTREGADO",
    "CANCELADA",
    "CANCELADO",
    "FACTURADA",
    "FACTURADO",
}
MECHANIC_ROLE_CODES = {"MECHANIC", "MECANICO"}
CHILE_TZ = ZoneInfo("America/Santiago")
INVALID_MECHANIC_NAMES = {"STRING", "TEST", "DEMO", "ADMIN DEMO"}


def _normalize(value: str | None) -> str:
    text = unicodedata.normalize("NFD", str(value or "").strip().upper())
    return "".join(char for char in text if unicodedata.category(char) != "Mn")


def _valid_mechanic_name(user: Usuario) -> bool:
    name = _normalize(getattr(user, "nombre", None))
    return bool(name) and name not in INVALID_MECHANIC_NAMES


def _is_mechanic(user: Usuario) -> bool:
    role_code = _normalize(getattr(getattr(user, "role", None), "code", None))
    legacy_role = _normalize(getattr(user, "rol", None))
    return _valid_mechanic_name(user) and (role_code in MECHANIC_ROLE_CODES or "MECANIC" in legacy_role or "TECNIC" in legacy_role)


class WorkshopControlService:
    def __init__(self, db: Session):
        self.db = db

    def summary(self):
        now = datetime.now(CHILE_TZ)
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=1)
        resources = self.db.scalars(
            select(WorkshopResource).where(WorkshopResource.active.is_(True))
        ).all()
        events = self.db.scalars(
            select(ScheduleEvent).where(
                ScheduleEvent.active.is_(True),
                ScheduleEvent.start_at < end,
                ScheduleEvent.end_at > start,
            )
        ).all()
        active = [e for e in events if e.status not in {"CANCELADA", "COMPLETADA"}]
        occupied_mechanics = {
            e.mechanic_resource_id for e in active if e.mechanic_resource_id
        }
        occupied_bays = {e.bay_resource_id for e in active if e.bay_resource_id}
        occupied_lifts = {e.lift_resource_id for e in active if e.lift_resource_id}
        counts = lambda resource_type: len(
            [r for r in resources if r.resource_type == resource_type]
        )
        mechanics, bays, lifts = (
            counts("MECHANIC"),
            counts("BAY"),
            counts("LIFT"),
        )
        statuses = dict(
            self.db.execute(
                select(OrdenTrabajo.estado, func.count(OrdenTrabajo.id)).group_by(
                    OrdenTrabajo.estado
                )
            ).all()
        )
        capacity = sum(
            float(r.capacity_hours or 0)
            for r in resources
            if r.resource_type == "MECHANIC"
        )
        committed = sum(float(e.estimated_hours or 0) for e in active)
        available_mechanics = self.available_mechanics()
        running_mechanic_ids = {
            mechanic_id
            for mechanic_id, state in self.db.execute(
                select(OrdenTrabajo.mecanico_id, OrdenTrabajo.estado).where(
                    OrdenTrabajo.mecanico_id.is_not(None)
                )
            ).all()
            if _normalize(state) in EXECUTION_STATES
        }
        working_mechanics = len(running_mechanic_ids)
        return {
            "generated_at": now,
            "resources": {
                "mechanics": {
                    "total": mechanics,
                    "occupied": len(occupied_mechanics),
                    "available": max(mechanics - len(occupied_mechanics), 0),
                },
                "bays": {
                    "total": bays,
                    "occupied": len(occupied_bays),
                    "available": max(bays - len(occupied_bays), 0),
                },
                "lifts": {
                    "total": lifts,
                    "occupied": len(occupied_lifts),
                    "available": max(lifts - len(occupied_lifts), 0),
                },
            },
            "mechanic_status": {
                "available": len(available_mechanics),
                "working": working_mechanics,
            },
            "capacity": {
                "available_hours": capacity,
                "committed_hours": committed,
                "occupation_percent": round(committed / capacity * 100, 2)
                if capacity
                else 0,
            },
            "work_orders": {
                "total": sum(statuses.values()),
                "by_status": statuses,
                "waiting_parts": statuses.get("Esperando repuestos", 0),
                "in_repair": statuses.get("En reparación", 0),
            },
            "today_events": len(events),
        }

    def available_mechanics(self):
        """Return active mechanics without a work order currently in execution."""
        users = self.db.scalars(
            select(Usuario).where(Usuario.activo.is_(True)).order_by(Usuario.nombre)
        ).all()
        mechanics = [user for user in users if _is_mechanic(user)]
        if not mechanics:
            return []

        mechanic_ids = [user.id for user in mechanics]
        orders = self.db.scalars(
            select(OrdenTrabajo)
            .where(OrdenTrabajo.mecanico_id.in_(mechanic_ids))
            .order_by(OrdenTrabajo.updated_at.desc(), OrdenTrabajo.id.desc())
        ).all()

        orders_by_mechanic: dict[int, list[OrdenTrabajo]] = {
            mechanic_id: [] for mechanic_id in mechanic_ids
        }
        for order in orders:
            orders_by_mechanic.setdefault(order.mecanico_id, []).append(order)

        result = []
        for mechanic in mechanics:
            assigned_orders = orders_by_mechanic.get(mechanic.id, [])
            running = [
                order
                for order in assigned_orders
                if _normalize(order.estado) in EXECUTION_STATES
            ]
            if running:
                continue

            pending = [
                order
                for order in assigned_orders
                if _normalize(order.estado) not in FINAL_STATES
                and _normalize(order.estado) not in EXECUTION_STATES
            ]
            completed = [
                order
                for order in assigned_orders
                if _normalize(order.estado) in FINAL_STATES
            ]
            last_completed = completed[0] if completed else None
            role_name = getattr(getattr(mechanic, "role", None), "name", None)

            result.append(
                {
                    "id": mechanic.id,
                    "name": mechanic.nombre,
                    "email": mechanic.correo,
                    "role": role_name or mechanic.rol or "Mecánico",
                    "specialty": "Mecánica general",
                    "status": "DISPONIBLE",
                    "pending_work_orders": len(pending),
                    "last_work_order": (
                        {
                            "id": last_completed.id,
                            "number": last_completed.numero_ot,
                            "completed_at": last_completed.updated_at,
                        }
                        if last_completed
                        else None
                    ),
                    "available_since": (
                        last_completed.updated_at if last_completed else mechanic.created_at
                    ),
                }
            )
        return result

    def board(self):
        events = self.db.scalars(
            select(ScheduleEvent)
            .where(ScheduleEvent.active.is_(True))
            .order_by(ScheduleEvent.start_at)
            .limit(200)
        ).all()
        return [
            {
                "id": e.id,
                "title": e.title,
                "status": e.status,
                "start_at": e.start_at,
                "end_at": e.end_at,
                "work_order_id": e.work_order_id,
                "mechanic_id": e.mechanic_resource_id,
                "bay_id": e.bay_resource_id,
                "lift_id": e.lift_resource_id,
                "estimated_hours": e.estimated_hours,
            }
            for e in events
        ]

    def reschedule(self, event_id, data, user: Usuario):
        event = self.db.get(ScheduleEvent, event_id)
        if not event:
            raise NotFoundException("Evento de agenda", event_id)
        if data.end_at <= data.start_at:
            raise ConflictException("La fecha de término debe ser posterior al inicio.")
        query = select(ScheduleEvent.id).where(
            ScheduleEvent.id != event_id,
            ScheduleEvent.active.is_(True),
            ScheduleEvent.start_at < data.end_at,
            ScheduleEvent.end_at > data.start_at,
        )
        conditions = []
        for column, value in (
            (ScheduleEvent.mechanic_resource_id, data.mechanic_resource_id),
            (ScheduleEvent.bay_resource_id, data.bay_resource_id),
            (ScheduleEvent.lift_resource_id, data.lift_resource_id),
        ):
            if value:
                conditions.append(column == value)
        if conditions:
            from sqlalchemy import or_

            conflict = self.db.scalar(query.where(or_(*conditions)).limit(1))
            if conflict:
                raise ConflictException(
                    "Existe una doble asignación de recurso.",
                    details={"conflicting_event_id": conflict},
                )
        before = {
            "start_at": str(event.start_at),
            "end_at": str(event.end_at),
            "mechanic_id": event.mechanic_resource_id,
            "bay_id": event.bay_resource_id,
            "lift_id": event.lift_resource_id,
        }
        event.start_at = data.start_at
        event.end_at = data.end_at
        event.estimated_hours = max(
            (data.end_at - data.start_at).total_seconds() / 3600, 0.25
        )
        event.mechanic_resource_id = data.mechanic_resource_id
        event.bay_resource_id = data.bay_resource_id
        event.lift_resource_id = data.lift_resource_id
        event.updated_by_id = user.id
        event.version = (event.version or 0) + 1
        import json

        self.db.add(
            ScheduleEventHistory(
                event_id=event.id,
                action="RESCHEDULED",
                previous_values=json.dumps(before),
                new_values=json.dumps(
                    {"start_at": str(event.start_at), "end_at": str(event.end_at)}
                ),
                reason=data.reason,
                user_id=user.id,
            )
        )
        self.db.commit()
        self.db.refresh(event)
        return {
            "id": event.id,
            "version": event.version,
            "start_at": event.start_at,
            "end_at": event.end_at,
        }
