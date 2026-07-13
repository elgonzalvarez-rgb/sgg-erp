from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    correo: EmailStr
    password: str = Field(min_length=6, max_length=128)


class RoleSession(BaseModel):
    id: int
    code: str
    name: str


class UsuarioSesion(BaseModel):
    id: int
    nombre: str
    correo: EmailStr
    activo: bool
    role: RoleSession
    permissions: list[str]


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    usuario: UsuarioSesion
