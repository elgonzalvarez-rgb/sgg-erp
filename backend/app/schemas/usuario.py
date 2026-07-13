from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr


# =====================================================
# AUTH
# =====================================================

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# =====================================================
# BASE
# =====================================================

class UsuarioBase(BaseModel):
    nombre: str
    email: EmailStr
    rol: str
    activo: bool = True


# =====================================================
# CREATE
# =====================================================

class UsuarioCreate(UsuarioBase):
    password: str


# =====================================================
# UPDATE
# =====================================================

class UsuarioUpdate(BaseModel):
    nombre: Optional[str] = None
    email: Optional[EmailStr] = None
    rol: Optional[str] = None
    activo: Optional[bool] = None
    password: Optional[str] = None


# =====================================================
# READ
# =====================================================

class UsuarioRead(UsuarioBase):
    id: int
    fecha_creacion: Optional[datetime] = None

    model_config = ConfigDict(
        from_attributes=True
    )


# =====================================================
# COMPATIBILIDAD
# =====================================================

UsuarioResponse = UsuarioRead