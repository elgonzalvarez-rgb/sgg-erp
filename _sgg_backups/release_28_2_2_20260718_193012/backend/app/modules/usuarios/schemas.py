from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserSession(BaseModel):
    id: int
    nombre: str
    correo: EmailStr
    activo: bool
    role_code: str
    role_name: str
    permissions: list[str]


class LoginRequest(BaseModel):
    correo: EmailStr
    password: str = Field(min_length=6, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    usuario: UserSession


class UserCreate(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    correo: EmailStr
    password: str = Field(min_length=12, max_length=128)
    role_code: str
    activo: bool = True


class UserUpdate(BaseModel):
    nombre: str | None = Field(default=None, min_length=2, max_length=100)
    correo: EmailStr | None = None
    password: str | None = Field(default=None, min_length=12, max_length=128)
    role_code: str | None = None
    activo: bool | None = None


class UserRead(BaseModel):
    id: int
    nombre: str
    correo: EmailStr
    activo: bool
    role_code: str
    role_name: str
    created_at: datetime
    updated_at: datetime
    ultimo_login: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
