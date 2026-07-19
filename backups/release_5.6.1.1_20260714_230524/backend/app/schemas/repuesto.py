from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class RepuestoBase(BaseModel):
    codigo: str = Field(min_length=1, max_length=50)
    nombre: str = Field(min_length=2, max_length=200)
    descripcion: str | None = Field(default=None, max_length=500)
    unidad: str | None = Field(default="UN", max_length=30)
    stock: float = Field(default=0, ge=0)
    stock_minimo: float = Field(default=0, ge=0)
    precio: float = Field(default=0, ge=0)
    ubicacion: str | None = Field(default=None, max_length=120)

    @field_validator("codigo", "nombre")
    @classmethod
    def strip_required(cls, value: str) -> str:
        return value.strip()


class RepuestoCreate(RepuestoBase):
    pass


class RepuestoUpdate(BaseModel):
    codigo: str | None = Field(default=None, max_length=50)
    nombre: str | None = Field(default=None, max_length=200)
    descripcion: str | None = Field(default=None, max_length=500)
    unidad: str | None = Field(default=None, max_length=30)
    stock_minimo: float | None = Field(default=None, ge=0)
    precio: float | None = Field(default=None, ge=0)
    ubicacion: str | None = Field(default=None, max_length=120)
    activo: bool | None = None


class RepuestoRead(RepuestoBase):
    id: int
    activo: bool
    stock_critico: bool = False
    created_at: datetime | None = None
    updated_at: datetime | None = None
    model_config = ConfigDict(from_attributes=True)


class MovimientoCreate(BaseModel):
    tipo: str = Field(pattern="^(ENTRADA|SALIDA|AJUSTE)$")
    cantidad: float
    motivo: str = Field(min_length=3, max_length=500)
    referencia: str | None = Field(default=None, max_length=120)
    costo_unitario: float | None = Field(default=None, ge=0)


class MovimientoRead(BaseModel):
    id: int
    repuesto_id: int
    orden_id: int | None
    usuario_id: int | None
    tipo: str
    cantidad: float
    stock_anterior: float
    stock_nuevo: float
    costo_unitario: float
    motivo: str | None
    referencia: str | None
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class InventarioResumen(BaseModel):
    total_productos: int
    productos_criticos: int
    productos_sin_stock: int
    valorizacion: float


RepuestoResponse = RepuestoRead
