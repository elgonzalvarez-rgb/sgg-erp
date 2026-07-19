from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr


# =====================================================
# BASE
# =====================================================

class ClienteBase(BaseModel):
    nombre: str
    rut: str
    telefono: Optional[str] = None
    email: Optional[EmailStr] = None
    direccion: Optional[str] = None


# =====================================================
# CREATE
# =====================================================

class ClienteCreate(ClienteBase):
    pass


# =====================================================
# UPDATE
# =====================================================

class ClienteUpdate(BaseModel):
    nombre: Optional[str] = None
    rut: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[EmailStr] = None
    direccion: Optional[str] = None


# =====================================================
# READ
# =====================================================

class ClienteRead(ClienteBase):
    id: int

    model_config = ConfigDict(
        from_attributes=True
    )


# Compatibilidad
ClienteResponse = ClienteRead