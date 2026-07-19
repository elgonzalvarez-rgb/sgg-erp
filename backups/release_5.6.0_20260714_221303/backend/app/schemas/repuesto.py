from typing import Optional

from pydantic import BaseModel, ConfigDict


# =====================================================
# BASE
# =====================================================

class RepuestoBase(BaseModel):
    codigo: str
    nombre: str
    descripcion: Optional[str] = None
    stock: int
    precio: float


# =====================================================
# CREATE
# =====================================================

class RepuestoCreate(RepuestoBase):
    pass


# =====================================================
# UPDATE
# =====================================================

class RepuestoUpdate(BaseModel):
    codigo: Optional[str] = None
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    stock: Optional[int] = None
    precio: Optional[float] = None


# =====================================================
# READ
# =====================================================

class RepuestoRead(RepuestoBase):
    id: int

    model_config = ConfigDict(
        from_attributes=True
    )


# Compatibilidad
RepuestoResponse = RepuestoRead