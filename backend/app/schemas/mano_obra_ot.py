from typing import Optional

from pydantic import BaseModel, ConfigDict


class ManoObraOTBase(BaseModel):

    orden_id: int
    descripcion: str
    horas: float
    valor_hora: float


class ManoObraOTCreate(ManoObraOTBase):
    pass


class ManoObraOTUpdate(BaseModel):

    descripcion: Optional[str] = None
    horas: Optional[float] = None
    valor_hora: Optional[float] = None


class ManoObraOTRead(ManoObraOTBase):

    id: int

    model_config = ConfigDict(
        from_attributes=True
    )


ManoObraOTResponse = ManoObraOTRead