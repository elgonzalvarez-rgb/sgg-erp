from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.receptions.constants import ReceptionPriority, ReceptionStatus
from app.modules.receptions.schemas import (
    ReceptionCancel,
    ReceptionCreate,
    ReceptionListItem,
    ReceptionRead,
)
from app.modules.receptions.service import ReceptionService
from app.modules.security.dependencies import require_permissions

router = APIRouter(prefix="/receptions", tags=["Recepción Inteligente"])


@router.get("/", response_model=list[ReceptionListItem])
def list_receptions(
    q: str | None = Query(default=None, max_length=120),
    reception_status: ReceptionStatus | None = Query(default=None, alias="status"),
    priority: ReceptionPriority | None = Query(default=None),
    client_id: int | None = Query(default=None, gt=0),
    vehicle_id: int | None = Query(default=None, gt=0),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("receptions.view")),
):
    return ReceptionService(db).list(
        query=q,
        status=reception_status.value if reception_status else None,
        priority=priority.value if priority else None,
        client_id=client_id,
        vehicle_id=vehicle_id,
        limit=limit,
        offset=offset,
    )


@router.get("/{reception_id}", response_model=ReceptionRead)
def get_reception(
    reception_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("receptions.view")),
):
    return ReceptionService(db).get(reception_id)


@router.post("/", response_model=ReceptionRead, status_code=status.HTTP_201_CREATED)
def create_reception(
    data: ReceptionCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permissions("receptions.manage")),
):
    return ReceptionService(db).create(data, current_user)


@router.post("/{reception_id}/generate-work-order", response_model=ReceptionRead)
def generate_work_order(
    reception_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("receptions.manage", "work_orders.create")),
):
    return ReceptionService(db).generate_work_order(reception_id)


@router.post("/{reception_id}/cancel", response_model=ReceptionRead)
def cancel_reception(
    reception_id: int,
    data: ReceptionCancel,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permissions("receptions.cancel")),
):
    return ReceptionService(db).cancel(reception_id, data, current_user)
