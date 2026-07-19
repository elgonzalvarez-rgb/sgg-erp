from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator
class RepuestoBase(BaseModel):
    codigo:str=Field(min_length=1,max_length=50); nombre:str=Field(min_length=2,max_length=200)
    descripcion:str|None=Field(default=None,max_length=500); categoria:str|None=Field(default=None,max_length=100)
    marca:str|None=Field(default=None,max_length=100); proveedor:str|None=Field(default=None,max_length=200)
    unidad:str=Field(default='UN',max_length=30); costo:float=Field(default=0,ge=0); precio:float=Field(default=0,ge=0)
    stock:float=Field(default=0,ge=0); stock_minimo:float=Field(default=0,ge=0); stock_maximo:float|None=Field(default=None,ge=0)
    ubicacion:str|None=Field(default=None,max_length=120); compatibilidad:str|None=Field(default=None,max_length=4000)
    lote_serie:str|None=Field(default=None,max_length=120); activo:bool=True
    @field_validator('codigo','nombre')
    @classmethod
    def strip_required(cls,v): return v.strip()
class RepuestoCreate(RepuestoBase): pass
class RepuestoUpdate(BaseModel):
    codigo:str|None=None; nombre:str|None=None; descripcion:str|None=None; categoria:str|None=None; marca:str|None=None
    proveedor:str|None=None; unidad:str|None=None; costo:float|None=Field(default=None,ge=0); precio:float|None=Field(default=None,ge=0)
    stock_minimo:float|None=Field(default=None,ge=0); stock_maximo:float|None=Field(default=None,ge=0)
    ubicacion:str|None=None; compatibilidad:str|None=None; lote_serie:str|None=None; activo:bool|None=None
class RepuestoRead(RepuestoBase):
    id:int; stock_critico:bool=False; created_at:datetime|None=None; updated_at:datetime|None=None
    model_config=ConfigDict(from_attributes=True)
class MovimientoCreate(BaseModel):
    tipo:str=Field(pattern='^(ENTRADA|SALIDA|AJUSTE)$'); cantidad:float; motivo:str=Field(min_length=3,max_length=500)
    referencia:str|None=None; costo_unitario:float|None=Field(default=None,ge=0)
class MovimientoRead(BaseModel):
    id:int; repuesto_id:int; orden_id:int|None; usuario_id:int|None; tipo:str; cantidad:float; stock_anterior:float
    stock_nuevo:float; costo_unitario:float; motivo:str|None; referencia:str|None; created_at:datetime
    model_config=ConfigDict(from_attributes=True)
class InventarioResumen(BaseModel):
    total_productos:int; productos_criticos:int; productos_sin_stock:int; valorizacion:float
RepuestoResponse=RepuestoRead
