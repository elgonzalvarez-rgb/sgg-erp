from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, model_validator

class ResourceData(BaseModel):
    id: str | int | None = None
    code: str | None = None
    name: str = Field(min_length=2, max_length=150)
    active: bool = True
    capacity_hours: float = Field(default=8, gt=0, le=24)

class ResourceRead(BaseModel):
    id: int
    resource_type: str
    code: str
    name: str
    active: bool
    capacity_hours: float
    model_config = ConfigDict(from_attributes=True)

class EventData(BaseModel):
    id: str | int | None = None
    title: str = Field(min_length=2, max_length=220)
    type: str = "RECORDATORIO"
    status: str = "PROGRAMADA"
    start: datetime
    end: datetime
    estimatedHours: float = Field(default=1, gt=0, le=200)
    client: str | None = Field(default=None, max_length=200)
    vehicle: str | None = Field(default=None, max_length=120)
    responsible: str | None = Field(default=None, max_length=150)
    notes: str | None = Field(default=None, max_length=5000)
    mechanicId: str | int | None = None
    bayId: str | int | None = None
    liftId: str | int | None = None
    client_id: int | None = None
    vehicle_id: int | None = None
    reception_id: int | None = None
    work_order_id: int | None = None
    version: int | None = None
    @model_validator(mode="after")
    def valid_range(self):
        if self.end <= self.start: raise ValueError("La fecha de término debe ser posterior al inicio.")
        return self

class SchedulingSettings(BaseModel):
    workdayStart: int = Field(default=8, ge=0, le=23)
    workdayEnd: int = Field(default=18, ge=1, le=24)
    slotMinutes: int = Field(default=60, ge=15, le=240)
    capacityHoursPerMechanic: float = Field(default=8, gt=0, le=24)

class SchedulingResources(BaseModel):
    mechanics: list[ResourceData] = Field(default_factory=list)
    bays: list[ResourceData] = Field(default_factory=list)
    lifts: list[ResourceData] = Field(default_factory=list)

class SchedulingState(BaseModel):
    events: list[EventData] = Field(default_factory=list, max_length=2000)
    resources: SchedulingResources = Field(default_factory=SchedulingResources)
    settings: SchedulingSettings = Field(default_factory=SchedulingSettings)

class EventHistoryRead(BaseModel):
    id: int
    action: str
    previous_values: str | None
    new_values: str | None
    reason: str | None
    user_id: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

class CapacityRead(BaseModel):
    start: datetime
    end: datetime
    available_hours: float
    committed_hours: float
    occupation_percent: float
    active_mechanics: int
    conflicts: int
