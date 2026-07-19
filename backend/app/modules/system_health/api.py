from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db

from .schemas import SystemHealthResponse
from .service import SystemHealthService
from app.models.usuario import Usuario
from app.modules.security.dependencies import require_permissions


router = APIRouter(
    prefix="/system-health",
    tags=["System Health"],
)


@router.get("/status", response_model=SystemHealthResponse)
def system_health_status(db: Session = Depends(get_db)):
    return SystemHealthService(db).build()


@router.get("/pro-readiness")
def pro_readiness(db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("settings.manage"))):
    return SystemHealthService(db).pro_readiness()
