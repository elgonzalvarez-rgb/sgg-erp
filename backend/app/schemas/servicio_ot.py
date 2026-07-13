from typing import Optional

from pydantic import BaseModel, ConfigDict


class ServicioOTBase(BaseModel):

    orden_id: int
    descripcion: str
    valor: float


class ServicioOTCreate(ServicioOTBase):
    pass


class ServicioOTUpdate(BaseModel):

    descripcion: Optional[str] = None
    valor: Optional[float] = None


class ServicioOTRead(ServicioOTBase):

    id: int

    model_config = ConfigDict(
        from_attributes=True
    )


ServicioOTResponse = ServicioOTRead