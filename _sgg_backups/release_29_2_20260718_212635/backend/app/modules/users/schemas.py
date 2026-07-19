from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.modules.security.schemas import RoleSummary


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    role_code: str = Field(default="TECNICO", min_length=2, max_length=40)
    active: bool = True


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    password: str | None = Field(default=None, min_length=12, max_length=128)
    role_code: str | None = Field(default=None, min_length=2, max_length=40)
    active: bool | None = None


class UserStatusUpdate(BaseModel):
    active: bool


class UserPasswordReset(BaseModel):
    new_password: str = Field(min_length=12, max_length=128)


class UserRead(BaseModel):
    id: int
    name: str
    email: EmailStr
    active: bool
    role: RoleSummary
    created_at: datetime
    updated_at: datetime
    last_login: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
