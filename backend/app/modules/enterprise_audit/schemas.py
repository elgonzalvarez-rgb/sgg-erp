from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class WorkflowValidationRequest(BaseModel):
    current_state: str = Field(min_length=2, max_length=50)
    target_state: str = Field(min_length=2, max_length=50)


class WorkflowValidationResponse(BaseModel):
    valid: bool
    current_state: str
    target_state: str
    allowed_targets: list[str]
    message: str


class AuditCreateRequest(BaseModel):
    entity: str = Field(min_length=2, max_length=100)
    entity_id: int = Field(gt=0)
    action: str = Field(min_length=2, max_length=30)
    description: str | None = None
    details: dict[str, Any] = Field(default_factory=dict)


class AuditItem(BaseModel):
    id: int
    entity: str
    entity_id: int
    action: str
    actor: str
    description: str | None
    details: dict[str, Any]
    created_at: datetime | None
