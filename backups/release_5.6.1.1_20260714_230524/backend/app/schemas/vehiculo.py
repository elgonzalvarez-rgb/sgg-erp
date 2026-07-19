from typing import Optional

from pydantic import BaseModel, ConfigDict


# =====================================================
# BASE
# =====================================================

class VehiculoBase(BaseModel):
    patente: str
    marca: str
    modelo: str
    anio: int
    color: Optional[str] = None
    kilometraje: Optional[int] = None
    cliente_id: int


# =====================================================
# CREATE
# =====================================================

class VehiculoCreate(VehiculoBase):
    pass


# =====================================================
# UPDATE
# =====================================================

class VehiculoUpdate(BaseModel):
    patente: Optional[str] = None
    marca: Optional[str] = None
    modelo: Optional[str] = None
    anio: Optional[int] = None
    color: Optional[str] = None
    kilometraje: Optional[int] = None
    cliente_id: Optional[int] = None


# =====================================================
# READ
# =====================================================

class VehiculoRead(VehiculoBase):
    id: int

    model_config = ConfigDict(
        from_attributes=True
    )


# Compatibilidad
VehiculoResponse = VehiculoRead