from datetime import date
from typing import Optional

from pydantic import BaseModel, ConfigDict


# =====================================================
# BASE
# =====================================================

class FacturaBase(BaseModel):
    numero: str
    fecha: date
    subtotal: float
    iva: float
    total: float
    orden_id: int


# =====================================================
# CREATE
# =====================================================

class FacturaCreate(FacturaBase):
    pass


# =====================================================
# UPDATE
# =====================================================

class FacturaUpdate(BaseModel):
    numero: Optional[str] = None
    fecha: Optional[date] = None
    subtotal: Optional[float] = None
    iva: Optional[float] = None
    total: Optional[float] = None


# =====================================================
# READ
# =====================================================

class FacturaRead(FacturaBase):
    id: int

    model_config = ConfigDict(
        from_attributes=True
    )


# Compatibilidad
FacturaResponse = FacturaRead