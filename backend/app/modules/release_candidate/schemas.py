from pydantic import BaseModel, Field


class ComponentStatus(BaseModel):
    name: str
    status: str
    detail: str | None = None


class ReleaseCandidateStatus(BaseModel):
    release: str
    environment: str
    database: str
    api: str
    components: list[ComponentStatus] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
