from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class ConfiguracionEmpresaBase(BaseModel):
    razon_social: str = Field(min_length=2, max_length=180)
    nombre_fantasia: str = Field(min_length=2, max_length=180)
    rut: Optional[str] = Field(default=None, max_length=20)
    giro: Optional[str] = Field(default=None, max_length=220)
    direccion: Optional[str] = Field(default=None, max_length=250)
    comuna: Optional[str] = Field(default=None, max_length=120)
    ciudad: Optional[str] = Field(default=None, max_length=120)
    region: Optional[str] = Field(default=None, max_length=120)
    telefono: Optional[str] = Field(default=None, max_length=40)
    correo: Optional[str] = Field(default=None, max_length=180)
    sitio_web: Optional[str] = Field(default=None, max_length=180)
    logo_url: Optional[str] = None
    color_primario: str = "#145DA0"
    moneda: str = "CLP"
    zona_horaria: str = "America/Santiago"
    tasa_iva: Decimal = Field(default=Decimal("19.00"), ge=0, le=100)
    folio_ot_prefijo: str = Field(default="OT", min_length=1, max_length=20)
    folio_recepcion_prefijo: str = Field(default="REC", min_length=1, max_length=20)
    permite_stock_negativo: bool = False
    exige_evidencia_cierre: bool = True
    activo: bool = True

    @field_validator("color_primario")
    @classmethod
    def validar_color(cls, value: str) -> str:
        value = value.strip()
        if len(value) != 7 or not value.startswith("#"):
            raise ValueError("El color debe usar formato hexadecimal #RRGGBB")
        int(value[1:], 16)
        return value.upper()


class ConfiguracionEmpresaUpdate(ConfiguracionEmpresaBase):
    pass


class ConfiguracionEmpresaOut(ConfiguracionEmpresaBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


class SucursalBase(BaseModel):
    codigo: str = Field(min_length=2, max_length=30)
    nombre: str = Field(min_length=2, max_length=150)
    direccion: Optional[str] = Field(default=None, max_length=250)
    comuna: Optional[str] = Field(default=None, max_length=120)
    ciudad: Optional[str] = Field(default=None, max_length=120)
    telefono: Optional[str] = Field(default=None, max_length=40)
    correo: Optional[str] = Field(default=None, max_length=180)
    es_principal: bool = False
    activa: bool = True


class SucursalCreate(SucursalBase):
    pass


class SucursalUpdate(SucursalBase):
    pass


class SucursalOut(SucursalBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
