import re
from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class VehiculoClienteRead(BaseModel):
    id: int
    rut: str | None = None
    nombre: str

    model_config = ConfigDict(from_attributes=True)

class VehiculoBase(BaseModel):
    cliente_id: int = Field(gt=0)
    patente: str = Field(min_length=4,max_length=15)
    vin: str | None = Field(default=None,max_length=50)
    marca: str = Field(min_length=2,max_length=100)
    modelo: str = Field(min_length=1,max_length=100)
    anio: int | None = Field(default=None,ge=1900,le=2100)
    tipo_vehiculo: str | None = Field(default=None,max_length=80)
    combustible: str | None = Field(default=None,max_length=50)
    kilometraje: int = Field(default=0,ge=0)
    color: str | None = Field(default=None,max_length=50)
    motor: str | None = Field(default=None,max_length=100)
    observaciones: str | None = Field(default=None,max_length=4000)
    ubicacion_equipo: str | None = Field(default=None,max_length=250)
    direccion_equipo: str | None = Field(default=None,max_length=250)
    contacto_responsable: str | None = Field(default=None,max_length=150)
    fecha_instalacion: date | None = None
    fecha_ultima_visita: date | None = None
    frecuencia_meses: int = Field(default=6, ge=1, le=24)
    proxima_visita: date | None = None
    activo: bool = True
    @field_validator('patente')
    @classmethod
    def normalize_plate(cls, value):
        normalized = value.strip().upper()
        if not re.fullmatch(r'[A-Z0-9]+', normalized):
            raise ValueError('Patente/Equipo solo puede contener letras y números, sin espacios ni símbolos.')
        return normalized

    @field_validator('vin', 'tipo_vehiculo', 'combustible', 'color', 'motor', 'observaciones', 'ubicacion_equipo', 'direccion_equipo', 'contacto_responsable', mode='before')
    @classmethod
    def empty_optional_text_to_none(cls, value):
        if value is None:
            return None
        normalized = str(value).strip()
        return normalized or None
class VehiculoCreate(VehiculoBase):
    @model_validator(mode='after')
    def validate_asset_type(self):
        allowed = {'VEHICULO_CAMION', 'CENTRAL_HIDRAULICA'}
        if self.tipo_vehiculo not in allowed:
            raise ValueError('Tipo de vehículo o equipo inválido.')
        return self
class VehiculoUpdate(BaseModel):
    cliente_id: int | None = Field(default=None, gt=0)
    patente: str | None = Field(default=None, min_length=4, max_length=15)
    vin: str | None = Field(default=None, max_length=50)
    marca: str | None = Field(default=None, min_length=2, max_length=100)
    modelo: str | None = Field(default=None, min_length=1, max_length=100)
    anio: int | None = Field(default=None, ge=1900, le=2100)
    tipo_vehiculo: str | None = Field(default=None, max_length=80)
    combustible: str | None = Field(default=None, max_length=50)
    kilometraje: int | None = Field(default=None, ge=0)
    color: str | None = Field(default=None, max_length=50)
    motor: str | None = Field(default=None, max_length=100)
    observaciones: str | None = Field(default=None, max_length=4000)
    ubicacion_equipo: str | None = Field(default=None,max_length=250)
    direccion_equipo: str | None = Field(default=None,max_length=250)
    contacto_responsable: str | None = Field(default=None,max_length=150)
    fecha_instalacion: date | None = None
    fecha_ultima_visita: date | None = None
    frecuencia_meses: int | None = Field(default=None, ge=1, le=24)
    proxima_visita: date | None = None
    activo: bool | None = None

    @field_validator('patente')
    @classmethod
    def normalize_optional_plate(cls, value):
        if value is None:
            return value
        normalized = value.strip().upper()
        if not re.fullmatch(r'[A-Z0-9]+', normalized):
            raise ValueError('Patente/Equipo solo puede contener letras y números, sin espacios ni símbolos.')
        return normalized

    @field_validator('vin', 'tipo_vehiculo', 'combustible', 'color', 'motor', 'observaciones', 'ubicacion_equipo', 'direccion_equipo', 'contacto_responsable', mode='before')
    @classmethod
    def empty_optional_update_text_to_none(cls, value):
        if value is None:
            return None
        normalized = str(value).strip()
        return normalized or None

class VehiculoRead(VehiculoBase):
    id:int
    cliente: VehiculoClienteRead | None = None
    model_config=ConfigDict(from_attributes=True)
VehiculoResponse=VehiculoRead
