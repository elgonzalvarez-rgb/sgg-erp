from typing import Optional

from pydantic import BaseModel
from pydantic import ConfigDict


# ==========================================
# BASE
# ==========================================

class PlanMantenimientoBase(BaseModel):
    nombre: str
    descripcion: Optional[str] = None

    tipo_control: str

    kilometros: Optional[int] = None
    horas: Optional[int] = None
    dias: Optional[int] = None

    activo: bool = True


# ==========================================
# CREATE
# ==========================================

class PlanMantenimientoCreate(
    PlanMantenimientoBase
):
    pass


# ==========================================
# UPDATE
# ==========================================

class PlanMantenimientoUpdate(BaseModel):

    nombre: Optional[str] = None
    descripcion: Optional[str] = None

    tipo_control: Optional[str] = None

    kilometros: Optional[int] = None
    horas: Optional[int] = None
    dias: Optional[int] = None

    activo: Optional[bool] = None


# ==========================================
# READ
# ==========================================

class PlanMantenimientoRead(
    PlanMantenimientoBase
):

    id: int

    model_config = ConfigDict(
        from_attributes=True
    )


# Compatibilidad

PlanMantenimientoResponse = PlanMantenimientoRead