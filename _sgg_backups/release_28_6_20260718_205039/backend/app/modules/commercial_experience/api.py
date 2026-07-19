from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import get_db

from .schemas import (
    CommercialSummary,
    CustomerPortalSnapshot,
    NotificationPreviewRequest,
    NotificationPreviewResponse,
)
from .service import CommercialExperienceService

router = APIRouter(
    prefix="/commercial-experience",
    tags=["Commercial Experience"],
)


@router.get("/summary", response_model=CommercialSummary)
def commercial_summary(db: Session = Depends(get_db)):
    return CommercialExperienceService(db).summary()


@router.get("/customers/{cliente_id}/portal", response_model=CustomerPortalSnapshot)
def customer_portal(cliente_id: int, db: Session = Depends(get_db)):
    result = CommercialExperienceService(db).customer_snapshot(cliente_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return result


@router.post("/notifications/preview", response_model=NotificationPreviewResponse)
def notification_preview(payload: NotificationPreviewRequest, db: Session = Depends(get_db)):
    result = CommercialExperienceService(db).notification_preview(
        cliente_id=payload.cliente_id,
        evento=payload.evento,
        referencia_id=payload.referencia_id,
        tipo=payload.tipo,
    )
    if result is None:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return result
