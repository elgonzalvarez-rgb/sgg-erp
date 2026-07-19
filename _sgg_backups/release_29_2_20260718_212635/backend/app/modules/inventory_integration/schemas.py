from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class ReservationCreate(BaseModel):
    spare_part_id: int = Field(gt=0)
    quantity: float = Field(gt=0)

class ShortageRequestCreate(BaseModel):
    spare_part_id: int = Field(gt=0)
    quantity: float = Field(gt=0)
    priority: str = Field(default="NORMAL", pattern="^(NORMAL|ALTA|CRITICA)$")
    notes: str | None = Field(default=None, max_length=1000)

class ShortageRequestRead(BaseModel):
    id: int
    number: str
    status: str
    work_order_id: int
    spare_part_id: int
    quantity: float
    message: str

class ReservationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    work_order_id: int
    spare_part_id: int
    quantity: float
    status: str
    created_by_id: int | None = None
    created_at: datetime
    updated_at: datetime
    spare_part_name: str | None = None
    spare_part_code: str | None = None

class InventoryAvailability(BaseModel):
    spare_part_id: int
    stock: float
    reserved: float
    available: float
    stock_minimum: float
    low_stock: bool

class OperationResult(BaseModel):
    success: bool = True
    message: str
    reservation: ReservationRead | None = None
    availability: InventoryAvailability | None = None
