from pydantic import BaseModel, ConfigDict, Field, field_validator

class VehiculoClienteRead(BaseModel):
    id: int
    rut: str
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
    activo: bool = True
    @field_validator('patente')
    @classmethod
    def normalize_plate(cls,v): return v.replace('-','').replace(' ','').upper()
class VehiculoCreate(VehiculoBase): pass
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
    activo: bool | None = None

    @field_validator('patente')
    @classmethod
    def normalize_optional_plate(cls, value):
        if value is None:
            return value
        return value.replace('-', '').replace(' ', '').upper()

class VehiculoRead(VehiculoBase):
    id:int
    cliente: VehiculoClienteRead | None = None
    model_config=ConfigDict(from_attributes=True)
VehiculoResponse=VehiculoRead
