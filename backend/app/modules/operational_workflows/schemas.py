from datetime import datetime

from pydantic import BaseModel, Field, model_validator


class ReceptionOperationalFlowCreate(BaseModel):
    start_at: datetime
    end_at: datetime
    mechanic_resource_id: int | None = Field(default=None, gt=0)
    bay_resource_id: int | None = Field(default=None, gt=0)
    lift_resource_id: int | None = Field(default=None, gt=0)
    responsible: str | None = Field(default=None, max_length=150)
    notes: str | None = Field(default=None, max_length=2000)
    create_work_order: bool = True

    @model_validator(mode="after")
    def validate_range(self):
        if self.end_at <= self.start_at:
            raise ValueError("end_at debe ser posterior a start_at")
        return self


class ReceptionOperationalFlowRead(BaseModel):
    correlation_id: str
    reception_id: int
    reception_number: str
    work_order_id: int
    work_order_number: str
    schedule_event_id: int
    schedule_event_uid: str
    schedule_status: str
    created_work_order: bool
    created_schedule_event: bool
