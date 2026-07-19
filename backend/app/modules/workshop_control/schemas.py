from datetime import datetime
from pydantic import BaseModel, Field
class RescheduleRequest(BaseModel):
    start_at: datetime
    end_at: datetime
    mechanic_resource_id: int | None = None
    bay_resource_id: int | None = None
    lift_resource_id: int | None = None
    reason: str = Field(default="Reprogramación operativa", max_length=500)
