from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ActivityItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    entity_type: str
    entity_id: int
    action: str
    actor: str
    description: str | None = None
    correlation_id: str | None = None
    details: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime | None = None


class ActivitySummary(BaseModel):
    total: int
    today: int
    by_action: dict[str, int]
    by_entity: dict[str, int]
    latest_correlation_id: str | None = None


class ActivityFeed(BaseModel):
    items: list[ActivityItem]
    total: int
    limit: int
    offset: int
