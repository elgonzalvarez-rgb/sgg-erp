from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.quotes.constants import QuoteStatus
from app.modules.quotes.schemas import (
    QuoteCreate,
    QuoteRead,
    QuoteReject,
    QuoteUpdate,
)
from app.modules.quotes.service import QuoteService
from app.modules.security.dependencies import require_permissions


router = APIRouter(prefix="/quotes", tags=["Cotizaciones 5.4.1"])


@router.get("/", response_model=list[QuoteRead])
def list_quotes(
    quote_status: QuoteStatus | None = Query(default=None, alias="status"),
    orden_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("work_orders.view")),
):
    return QuoteService(db).list(
        estado=quote_status.value if quote_status else None,
        orden_id=orden_id,
    )


@router.get("/{quote_id}", response_model=QuoteRead)
def get_quote(
    quote_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("work_orders.view")),
):
    return QuoteService(db).get(quote_id)


@router.post(
    "/",
    response_model=QuoteRead,
    status_code=status.HTTP_201_CREATED,
)
def create_quote(
    data: QuoteCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("work_orders.update")
    ),
):
    return QuoteService(db).create(data, current_user)


@router.put("/{quote_id}", response_model=QuoteRead)
def update_quote(
    quote_id: int,
    data: QuoteUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("work_orders.update")
    ),
):
    return QuoteService(db).update(quote_id, data, current_user)


@router.post("/{quote_id}/send", response_model=QuoteRead)
def send_quote(
    quote_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("work_orders.update")
    ),
):
    return QuoteService(db).send(quote_id, current_user)


@router.post("/{quote_id}/approve", response_model=QuoteRead)
def approve_quote(
    quote_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("work_orders.update")
    ),
):
    return QuoteService(db).approve(quote_id, current_user)


@router.post("/{quote_id}/reject", response_model=QuoteRead)
def reject_quote(
    quote_id: int,
    data: QuoteReject,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("work_orders.update")
    ),
):
    return QuoteService(db).reject(quote_id, data, current_user)
