from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.security.dependencies import require_permissions
from app.modules.workshop_control.schemas import RescheduleRequest
from app.modules.workshop_control.service import WorkshopControlService
router=APIRouter(prefix="/workshop-control",tags=["Control Vivo del Taller 7.6.2-7.6.3"])
@router.get("/summary")
def summary(db:Session=Depends(get_db),_:Usuario=Depends(require_permissions("receptions.view"))): return WorkshopControlService(db).summary()
@router.get("/available-mechanics")
def available_mechanics(db:Session=Depends(get_db),_:Usuario=Depends(require_permissions("receptions.view"))): return WorkshopControlService(db).available_mechanics()
@router.get("/board")
def board(db:Session=Depends(get_db),_:Usuario=Depends(require_permissions("receptions.view"))): return WorkshopControlService(db).board()
@router.post("/events/{event_id}/reschedule")
def reschedule(event_id:int,data:RescheduleRequest,db:Session=Depends(get_db),user:Usuario=Depends(require_permissions("receptions.manage"))): return WorkshopControlService(db).reschedule(event_id,data,user)
