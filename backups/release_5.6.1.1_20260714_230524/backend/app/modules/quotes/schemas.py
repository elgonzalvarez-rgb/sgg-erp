from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.modules.quotes.constants import QuoteItemType, QuoteStatus


class QuoteItemCreate(BaseModel):
    tipo: QuoteItemType
    descripcion: str = Field(min_length=2, max_length=500)
    cantidad: float = Field(gt=0, le=100000)
    precio_unitario: float = Field(ge=0, le=1000000000)
    descuento: float = Field(default=0, ge=0, le=1000000000)

    @field_validator("descripcion")
    @classmethod
    def normalize_description(cls, value: str) -> str:
        return value.strip()


class QuoteCreate(BaseModel):
    orden_id: int = Field(gt=0)
    observaciones: str | None = Field(default=None, max_length=4000)
    copiar_desde_ot: bool = True


class QuoteUpdate(BaseModel):
    observaciones: str | None = Field(default=None, max_length=4000)
    descuento: float = Field(default=0, ge=0, le=1000000000)
    items: list[QuoteItemCreate] = Field(default_factory=list)


class QuoteReject(BaseModel):
    motivo: str = Field(min_length=5, max_length=2000)

    @field_validator("motivo")
    @classmethod
    def normalize_reason(cls, value: str) -> str:
        return value.strip()


class QuoteItemRead(BaseModel):
    id: int
    tipo: str
    descripcion: str
    cantidad: float
    precio_unitario: float
    descuento: float
    total: float
    origen_id: int | None
    model_config = ConfigDict(from_attributes=True)


class QuoteOrderSummary(BaseModel):
    id: int
    numero_ot: str
    estado: str
    diagnostico: str | None
    model_config = ConfigDict(from_attributes=True)


class QuoteRead(BaseModel):
    id: int
    numero: str
    orden_id: int
    version: int
    estado: QuoteStatus
    observaciones: str | None
    subtotal: float
    descuento: float
    iva: float
    total: float
    enviada_en: datetime | None
    aprobada_en: datetime | None
    rechazada_en: datetime | None
    motivo_rechazo: str | None
    created_at: datetime
    updated_at: datetime
    orden: QuoteOrderSummary
    items: list[QuoteItemRead] = Field(default_factory=list)
    model_config = ConfigDict(from_attributes=True)


class QuoteHistoryRead(BaseModel):
    id: int
    accion: str
    comentario: str | None
    fecha: datetime
    usuario: str | None
