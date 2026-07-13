from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


# =====================================================
# BASE
# =====================================================

class HistorialOTBase(BaseModel):

    orden_id: int
    descripcion: str


# =====================================================
# CREATE
# =====================================================

class HistorialOTCreate(HistorialOTBase):
    pass


# =====================================================
# UPDATE
# =====================================================

class HistorialOTUpdate(BaseModel):

    descripcion: Optional[str] = None


# =====================================================
# READ
# =====================================================

class HistorialOTRead(HistorialOTBase):

    id: int
    fecha: Optional[datetime] = None

    model_config = ConfigDict(
        from_attributes=True
    )


HistorialOTResponse = HistorialOTRead