from datetime import date

from pydantic import BaseModel


class ProgramacionMantenimientoBase(BaseModel):
    plan_id: int
    vehiculo_id: int
    proximo_km: int | None = None
    proxima_fecha: date | None = None
    proximas_horas: int | None = None
    alerta_generada: bool = False
    ot_generada: bool = False


class ProgramacionMantenimientoCreate(ProgramacionMantenimientoBase):
    pass


class ProgramacionMantenimientoUpdate(BaseModel):
    plan_id: int | None = None
    vehiculo_id: int | None = None
    proximo_km: int | None = None
    proxima_fecha: date | None = None
    proximas_horas: int | None = None
    alerta_generada: bool | None = None
    ot_generada: bool | None = None


class ProgramacionMantenimientoRead(ProgramacionMantenimientoBase):
    id: int

    model_config = {
        "from_attributes": True
    }