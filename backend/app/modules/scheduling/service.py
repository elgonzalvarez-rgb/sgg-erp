from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.core.exceptions import ConflictException, NotFoundException, BadRequestException
from app.models.usuario import Usuario
from app.modules.scheduling.models import ScheduleEvent, WorkshopResource
from app.modules.scheduling.repository import SchedulingRepository
from app.modules.scheduling.schemas import SchedulingState

TYPE_MAP={"mechanics":"MECHANIC","bays":"BAY","lifts":"LIFT"}
class SchedulingService:
    def __init__(self,db:Session): self.db=db; self.repo=SchedulingRepository(db)
    def _resource_id(self,value,resource_type):
        if value in (None,""): return None
        try:
            numeric=int(value)
            r=self.repo.resource(numeric)
            if r and r.resource_type==resource_type: return r.id
        except (TypeError,ValueError): pass
        r=self.repo.resource_by_code(resource_type,str(value))
        return r.id if r else None
    def _snapshot(self,e):
        return {"title":e.title,"status":e.status,"start":e.start_at,"end":e.end_at,"mechanic_id":e.mechanic_resource_id,"bay_id":e.bay_resource_id,"lift_id":e.lift_resource_id,"version":e.version}
    def _assert_conflict_free(self,e,exclude_id=None):
        conflicts=self.repo.conflicts(e.start_at,e.end_at,e.mechanic_resource_id,e.bay_resource_id,e.lift_resource_id,exclude_id)
        if conflicts:
            raise ConflictException("Existe un conflicto de programación para el recurso seleccionado.",details={"conflicting_event_ids":[x.id for x in conflicts]})
    def get_state(self):
        resources=self.repo.resources(); grouped={"mechanics":[],"bays":[],"lifts":[]}
        reverse={"MECHANIC":"mechanics","BAY":"bays","LIFT":"lifts"}
        for r in resources:
            grouped[reverse[r.resource_type]].append({"id":r.id,"code":r.code,"name":r.name,"active":r.active,"capacity_hours":r.capacity_hours})
        events=[]
        for e in self.repo.events():
            events.append({"id":e.id,"title":e.title,"type":e.event_type,"status":e.status,"start":e.start_at,"end":e.end_at,"estimatedHours":e.estimated_hours,"client":e.client_name,"vehicle":e.vehicle_label,"responsible":e.responsible,"notes":e.notes,"mechanicId":e.mechanic_resource_id or "","bayId":e.bay_resource_id or "","liftId":e.lift_resource_id or "","client_id":e.client_id,"vehicle_id":e.vehicle_id,"reception_id":e.reception_id,"work_order_id":e.work_order_id,"version":e.version})
        return {"events":events,"resources":grouped,"settings":{"workdayStart":8,"workdayEnd":18,"slotMinutes":60,"capacityHoursPerMechanic":8}}
    def replace_state(self,data:SchedulingState,user:Usuario):
        resource_ids={}
        for group,resource_type in TYPE_MAP.items():
            for position,item in enumerate(getattr(data.resources,group),1):
                code=(item.code or (str(item.id) if item.id else f"{resource_type[:3]}-{position:03d}")).upper()
                resource=self.repo.resource_by_code(resource_type,code)
                if not resource:
                    resource=WorkshopResource(resource_type=resource_type,code=code,name=item.name,active=item.active,capacity_hours=item.capacity_hours); self.db.add(resource); self.db.flush()
                else:
                    resource.name=item.name; resource.active=item.active; resource.capacity_hours=item.capacity_hours
                resource_ids[(group,str(item.id))]=resource.id
        incoming=set()
        for item in data.events:
            uid=str(item.id or f"event-{item.start.timestamp()}-{item.title}")
            incoming.add(uid)
            e=self.repo.event_by_uid(uid)
            creating=e is None
            if creating:
                e=ScheduleEvent(client_uid=uid,created_by_id=user.id,updated_by_id=user.id)
                self.db.add(e)
            elif item.version and item.version!=e.version:
                raise ConflictException("El evento fue modificado por otro usuario.",details={"event_id":e.id,"server_version":e.version})
            before=None if creating else self._snapshot(e)
            e.title=item.title.strip(); e.event_type=item.type; e.status=item.status; e.start_at=item.start; e.end_at=item.end; e.estimated_hours=item.estimatedHours
            e.client_name=item.client; e.vehicle_label=item.vehicle; e.responsible=item.responsible; e.notes=item.notes
            e.client_id=item.client_id; e.vehicle_id=item.vehicle_id; e.reception_id=item.reception_id; e.work_order_id=item.work_order_id
            e.mechanic_resource_id=resource_ids.get(("mechanics",str(item.mechanicId))) or self._resource_id(item.mechanicId,"MECHANIC")
            e.bay_resource_id=resource_ids.get(("bays",str(item.bayId))) or self._resource_id(item.bayId,"BAY")
            e.lift_resource_id=resource_ids.get(("lifts",str(item.liftId))) or self._resource_id(item.liftId,"LIFT")
            e.active=True; e.updated_by_id=user.id; e.version=(e.version or 0)+1
            self.db.flush(); self._assert_conflict_free(e,e.id)
            self.repo.add_history(e.id,"CREATED" if creating else "UPDATED",user.id,before,self._snapshot(e))
        for e in self.repo.events(active_only=True):
            if e.client_uid not in incoming:
                before=self._snapshot(e); e.active=False; e.updated_by_id=user.id; e.version+=1; self.repo.add_history(e.id,"DEACTIVATED",user.id,before,self._snapshot(e))
        self.db.commit(); return self.get_state()
    def history(self,event_id):
        e=self.repo.event(event_id)
        if not e: raise NotFoundException("Evento de agenda",event_id)
        return e.history
    def capacity(self,start,end):
        events=self.repo.events(start,end); mechanics=[r for r in self.repo.resources() if r.resource_type=="MECHANIC" and r.active]
        days=max(1,(end-start).days); available=sum(r.capacity_hours for r in mechanics)*min(days,5)
        committed=sum(float(e.estimated_hours or 0) for e in events if e.status not in {"CANCELADA","COMPLETADA"})
        conflicts=0
        for e in events:
            if self.repo.conflicts(e.start_at,e.end_at,e.mechanic_resource_id,e.bay_resource_id,e.lift_resource_id,e.id): conflicts+=1
        return {"start":start,"end":end,"available_hours":available,"committed_hours":committed,"occupation_percent":round((committed/available*100) if available else 0,2),"active_mechanics":len(mechanics),"conflicts":conflicts}
