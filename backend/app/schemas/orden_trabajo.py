from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


# =====================================================
# BASE
# =====================================================

class OrdenTrabajoBase(BaseModel):
    vehiculo_id: int
    descripcion: str
    estado: str = "ABIERTA"


# =====================================================
# CREATE
# =====================================================

class OrdenTrabajoCreate(OrdenTrabajoBase):
    pass


# =====================================================
# UPDATE
# =====================================================

class OrdenTrabajoUpdate(BaseModel):
    descripcion: Optional[str] = None
    estado: Optional[str] = None


# =====================================================
# READ
# =====================================================

class OrdenTrabajoRead(OrdenTrabajoBase):
    id: int
    numero_ot: Optional[str] = None
    fecha_creacion: Optional[datetime] = None

    model_config = ConfigDict(
        from_attributes=True
    )


# Compatibilidad
OrdenTrabajoResponse = OrdenTrabajoRead