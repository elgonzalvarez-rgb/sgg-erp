from pydantic import BaseModel, ConfigDict, Field


class PermissionRead(BaseModel):
    id: int
    code: str
    name: str
    module: str
    description: str | None = None

    model_config = ConfigDict(from_attributes=True)


class RoleSummary(BaseModel):
    id: int
    code: str
    name: str

    model_config = ConfigDict(from_attributes=True)


class RoleRead(RoleSummary):
    description: str | None = None
    active: bool
    is_system: bool
    permissions: list[PermissionRead] = Field(default_factory=list)
