from pydantic import BaseModel, Field

class ShortageRequestItem(BaseModel):
    spare_part_id: int = Field(gt=0)
    required_quantity: float = Field(gt=0)

class ShortageItem(BaseModel):
    spare_part_id: int
    code: str | None = None
    description: str
    required_quantity: float
    physical_stock: float
    reserved_stock: float
    available_stock: float
    shortage_quantity: float
    suggested_supplier_id: int | None = None
    suggested_supplier_name: str | None = None
    expected_lead_time_days: int | None = None
    last_price: float | None = None

class ShortageAnalysisRequest(BaseModel):
    items: list[ShortageRequestItem] = Field(min_length=1)

class ShortageAnalysisResponse(BaseModel):
    work_order_id: int
    has_shortages: bool
    items: list[ShortageItem]

class AutomaticRequisitionRequest(ShortageAnalysisRequest):
    priority: str = Field(default="ALTA", pattern="^(NORMAL|ALTA|CRITICA)$")
    submit_immediately: bool = True
    cost_center: str | None = Field(default=None, max_length=150)
    notes: str | None = Field(default=None, max_length=4000)

class AutomaticRequisitionResponse(BaseModel):
    created: bool
    message: str
    work_order_id: int
    requisition_id: int | None = None
    requisition_number: str | None = None
    requisition_status: str | None = None
    shortages: list[ShortageItem]
