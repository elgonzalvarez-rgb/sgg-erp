from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db

from .schemas import SystemHealthResponse
from .service import SystemHealthService


router = APIRouter(
    prefix="/system-health",
    tags=["System Health"],
)


@router.get("/status", response_model=SystemHealthResponse)
def system_health_status(db: Session = Depends(get_db)):
    return SystemHealthService(db).build()
