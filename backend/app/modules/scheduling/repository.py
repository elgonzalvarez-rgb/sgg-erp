from datetime import datetime
from sqlalchemy import and_, or_, select
from sqlalchemy.orm import Session
from app.modules.scheduling.models import ScheduleEvent, ScheduleEventHistory, WorkshopResource

class SchedulingRepository:
    def __init__(self, db: Session): self.db=db
    def resources(self): return list(self.db.scalars(select(WorkshopResource).order_by(WorkshopResource.resource_type, WorkshopResource.name)).all())
    def resource(self, resource_id): return self.db.get(WorkshopResource, resource_id) if resource_id else None
    def resource_by_code(self, resource_type, code):
        return self.db.scalar(select(WorkshopResource).where(WorkshopResource.resource_type==resource_type, WorkshopResource.code==code))
    def events(self, start=None, end=None, active_only=True):
        q=select(ScheduleEvent)
        if active_only: q=q.where(ScheduleEvent.active.is_(True))
        if start: q=q.where(ScheduleEvent.end_at>start)
        if end: q=q.where(ScheduleEvent.start_at<end)
        return list(self.db.scalars(q.order_by(ScheduleEvent.start_at, ScheduleEvent.id)).unique().all())
    def event(self,event_id): return self.db.get(ScheduleEvent,event_id)
    def event_by_uid(self,uid): return self.db.scalar(select(ScheduleEvent).where(ScheduleEvent.client_uid==uid))
    def conflicts(self, start, end, mechanic_id=None, bay_id=None, lift_id=None, exclude_id=None):
        resources=[]
        if mechanic_id: resources.append(ScheduleEvent.mechanic_resource_id==mechanic_id)
        if bay_id: resources.append(ScheduleEvent.bay_resource_id==bay_id)
        if lift_id: resources.append(ScheduleEvent.lift_resource_id==lift_id)
        if not resources: return []
        q=select(ScheduleEvent).where(ScheduleEvent.active.is_(True), ScheduleEvent.start_at<end, ScheduleEvent.end_at>start, or_(*resources))
        if exclude_id: q=q.where(ScheduleEvent.id!=exclude_id)
        return list(self.db.scalars(q).all())
    def add_history(self,event_id,action,user_id,before=None,after=None,reason=None):
        import json
        self.db.add(ScheduleEventHistory(event_id=event_id,action=action,user_id=user_id,previous_values=json.dumps(before,ensure_ascii=False,default=str) if before else None,new_values=json.dumps(after,ensure_ascii=False,default=str) if after else None,reason=reason))
