from pydantic import BaseModel, ConfigDict, Field, field_validator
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
    cliente_id:int|None=None; patente:str|None=None; vin:str|None=None; marca:str|None=None; modelo:str|None=None
    anio:int|None=None; tipo_vehiculo:str|None=None; combustible:str|None=None; kilometraje:int|None=None
    color:str|None=None; motor:str|None=None; observaciones:str|None=None; activo:bool|None=None
class VehiculoRead(VehiculoBase):
    id:int
    model_config=ConfigDict(from_attributes=True)
VehiculoResponse=VehiculoRead
