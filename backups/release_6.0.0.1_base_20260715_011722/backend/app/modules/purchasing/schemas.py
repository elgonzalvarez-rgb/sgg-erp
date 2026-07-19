from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class SupplierBase(BaseModel):
    rut: str = Field(min_length=7, max_length=20)
    razon_social: str = Field(min_length=2, max_length=200)
    nombre_fantasia: str | None = Field(default=None, max_length=200)
    giro: str | None = Field(default=None, max_length=200)
    contacto: str | None = Field(default=None, max_length=150)
    telefono: str | None = Field(default=None, max_length=40)
    email: EmailStr | None = None
    sitio_web: str | None = Field(default=None, max_length=250)
    direccion: str | None = Field(default=None, max_length=300)
    comuna: str | None = Field(default=None, max_length=100)
    ciudad: str | None = Field(default=None, max_length=100)
    region: str | None = Field(default=None, max_length=100)
    banco: str | None = Field(default=None, max_length=120)
    tipo_cuenta: str | None = Field(default=None, max_length=80)
    numero_cuenta: str | None = Field(default=None, max_length=100)
    condicion_pago: str | None = Field(default=None, max_length=120)
    dias_credito: int = Field(default=0, ge=0, le=365)
    plazo_entrega_dias: int = Field(default=0, ge=0, le=365)
    observaciones: str | None = Field(default=None, max_length=4000)
    activo: bool = True

    @field_validator("rut", "razon_social")
    @classmethod
    def normalize_required(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("El campo es obligatorio.")
        return value.upper() if "." in value or "-" in value else value


class SupplierCreate(SupplierBase):
    pass


class SupplierUpdate(BaseModel):
    rut: str | None = Field(default=None, min_length=7, max_length=20)
    razon_social: str | None = Field(default=None, min_length=2, max_length=200)
    nombre_fantasia: str | None = None
    giro: str | None = None
    contacto: str | None = None
    telefono: str | None = None
    email: EmailStr | None = None
    sitio_web: str | None = None
    direccion: str | None = None
    comuna: str | None = None
    ciudad: str | None = None
    region: str | None = None
    banco: str | None = None
    tipo_cuenta: str | None = None
    numero_cuenta: str | None = None
    condicion_pago: str | None = None
    dias_credito: int | None = Field(default=None, ge=0, le=365)
    plazo_entrega_dias: int | None = Field(default=None, ge=0, le=365)
    observaciones: str | None = None
    activo: bool | None = None


class SupplierRead(SupplierBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SupplierPartCreate(BaseModel):
    repuesto_id: int = Field(gt=0)
    codigo_proveedor: str | None = Field(default=None, max_length=100)
    precio_ultimo: float = Field(default=0, ge=0)
    plazo_entrega_dias: int = Field(default=0, ge=0, le=365)
    compra_minima: float = Field(default=1, gt=0)
    es_preferido: bool = False
    observaciones: str | None = Field(default=None, max_length=2000)


class PartSummary(BaseModel):
    id: int
    codigo: str
    nombre: str
    marca: str | None
    stock: float
    model_config = ConfigDict(from_attributes=True)


class SupplierPartRead(BaseModel):
    id: int
    proveedor_id: int
    repuesto_id: int
    codigo_proveedor: str | None
    precio_ultimo: float
    plazo_entrega_dias: int
    compra_minima: float
    es_preferido: bool
    observaciones: str | None
    updated_at: datetime
    repuesto: PartSummary

    model_config = ConfigDict(from_attributes=True)
