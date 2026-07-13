from typing import Optional

from pydantic import BaseModel, ConfigDict


class RepuestoOTBase(BaseModel):

    orden_id: int
    repuesto_id: int
    cantidad: int
    precio_unitario: float


class RepuestoOTCreate(RepuestoOTBase):
    pass


class RepuestoOTUpdate(BaseModel):

    cantidad: Optional[int] = None
    precio_unitario: Optional[float] = None


class RepuestoOTRead(RepuestoOTBase):

    id: int

    model_config = ConfigDict(
        from_attributes=True
    )


RepuestoOTResponse = RepuestoOTRead