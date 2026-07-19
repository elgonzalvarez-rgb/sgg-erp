from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.scheduling.schemas import CapacityRead, EventHistoryRead, SchedulingState
from app.modules.scheduling.service import SchedulingService
from app.modules.security.dependencies import require_permissions
router=APIRouter(prefix="/scheduling",tags=["Programación del Taller"])
@router.get("/state",response_model=SchedulingState)
def get_state(db:Session=Depends(get_db),_:Usuario=Depends(require_permissions("receptions.view"))): return SchedulingService(db).get_state()
@router.put("/state",response_model=SchedulingState)
def replace_state(data:SchedulingState,db:Session=Depends(get_db),user:Usuario=Depends(require_permissions("receptions.manage"))): return SchedulingService(db).replace_state(data,user)
@router.get("/events/{event_id}/history",response_model=list[EventHistoryRead])
def history(event_id:int,db:Session=Depends(get_db),_:Usuario=Depends(require_permissions("receptions.view"))): return SchedulingService(db).history(event_id)
@router.get("/capacity",response_model=CapacityRead)
def capacity(start:datetime|None=Query(None),end:datetime|None=Query(None),db:Session=Depends(get_db),_:Usuario=Depends(require_permissions("receptions.view"))):
    now=datetime.now(timezone.utc); start=start or now; end=end or (start+timedelta(days=7)); return SchedulingService(db).capacity(start,end)
