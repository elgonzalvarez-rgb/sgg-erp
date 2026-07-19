from pydantic import BaseModel, Field


class HealthCheckItem(BaseModel):
    key: str
    status: str
    detail: str
    severity: str = "info"


class SystemHealthResponse(BaseModel):
    product: str
    release: str
    environment: str
    api_status: str
    database_status: str
    checks: list[HealthCheckItem] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
