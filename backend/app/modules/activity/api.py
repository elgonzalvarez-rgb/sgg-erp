from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.activity.schemas import ActivityFeed, ActivitySummary
from app.modules.activity.service import ActivityService
from app.modules.security.dependencies import require_permissions

router = APIRouter(prefix="/activity", tags=["Actividad y trazabilidad"])


@router.get("/recent", response_model=ActivityFeed)
def recent_activity(
    limit: int = Query(25, ge=1, le=100),
    offset: int = Query(0, ge=0),
    entity_type: str | None = Query(None, max_length=100),
    action: str | None = Query(None, max_length=30),
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("dashboard.view")),
):
    return ActivityService(db).feed(
        limit=limit,
        offset=offset,
        entity_type=entity_type,
        action=action,
    )


@router.get("/summary", response_model=ActivitySummary)
def activity_summary(
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("dashboard.view")),
):
    return ActivityService(db).summary()
