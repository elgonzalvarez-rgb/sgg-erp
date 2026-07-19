from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.modules.enterprise_audit.schemas import (
    AuditCreateRequest,
    AuditItem,
    WorkflowValidationRequest,
    WorkflowValidationResponse,
)
from app.modules.enterprise_audit.service import EnterpriseAuditService, WORK_ORDER_TRANSITIONS

router = APIRouter(prefix="/enterprise-audit", tags=["Auditoría Enterprise"])


@router.get("/workflow/states")
def workflow_states():
    return {
        "success": True,
        "data": {
            "states": list(WORK_ORDER_TRANSITIONS.keys()),
            "transitions": {key: list(value) for key, value in WORK_ORDER_TRANSITIONS.items()},
        },
    }


@router.post("/workflow/validate", response_model=WorkflowValidationResponse)
def validate_workflow(payload: WorkflowValidationRequest, db: Session = Depends(get_db)):
    return EnterpriseAuditService(db).validate_transition(
        payload.current_state,
        payload.target_state,
    )


@router.post("/events", response_model=AuditItem, status_code=201)
def create_event(payload: AuditCreateRequest, db: Session = Depends(get_db)):
    row = EnterpriseAuditService(db).record(
        entity=payload.entity,
        entity_id=payload.entity_id,
        action=payload.action,
        actor="Sistema",
        description=payload.description,
        details=payload.details,
    )
    return EnterpriseAuditService._serialize(row)


@router.get("/events", response_model=list[AuditItem])
def recent_events(
    limit: int = Query(default=50, ge=1, le=200),
    entity: str | None = None,
    db: Session = Depends(get_db),
):
    return EnterpriseAuditService(db).recent(limit=limit, entity=entity)
