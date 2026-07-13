from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


# =====================================================
# BASE
# =====================================================

class RecepcionOTBase(BaseModel):
    orden_id: int
    observacion: Optional[str] = None
    kilometraje: Optional[int] = None


# =====================================================
# CREATE
# =====================================================

class RecepcionOTCreate(RecepcionOTBase):
    pass


# =====================================================
# UPDATE
# =====================================================

class RecepcionOTUpdate(BaseModel):
    observacion: Optional[str] = None
    kilometraje: Optional[int] = None


# =====================================================
# READ
# =====================================================

class RecepcionOTRead(RecepcionOTBase):

    id: int
    fecha: Optional[datetime] = None

    model_config = ConfigDict(
        from_attributes=True
    )


RecepcionOTResponse = RecepcionOTRead