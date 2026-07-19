from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.modules.receptions.constants import (
    ChecklistStatus,
    FUEL_LEVELS,
    ReceptionPriority,
    ReceptionStatus,
)


class ReceptionChecklistCreate(BaseModel):
    codigo: str = Field(min_length=2, max_length=60)
    nombre: str = Field(min_length=2, max_length=120)
    estado: ChecklistStatus = ChecklistStatus.GOOD
    comentario: str | None = Field(default=None, max_length=1000)


class ReceptionChecklistRead(ReceptionChecklistCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


class ReceptionAccessoryCreate(BaseModel):
    nombre: str = Field(min_length=2, max_length=120)
    entregado: bool = True
    observacion: str | None = Field(default=None, max_length=1000)


class ReceptionAccessoryRead(ReceptionAccessoryCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


class ReceptionCreate(BaseModel):
    cliente_id: int = Field(gt=0)
    vehiculo_id: int = Field(gt=0)
    prioridad: ReceptionPriority = ReceptionPriority.NORMAL
    motivo_ingreso: str = Field(min_length=5, max_length=4000)
    kilometraje: int | None = Field(default=None, ge=0)
    horometro: int | None = Field(default=None, ge=0)
    nivel_combustible: str | None = None
    observaciones: str | None = Field(default=None, max_length=4000)
    danos_visibles: str | None = Field(default=None, max_length=4000)
    checklist: list[ReceptionChecklistCreate] = Field(default_factory=list, max_length=50)
    accesorios: list[ReceptionAccessoryCreate] = Field(default_factory=list, max_length=50)
    generar_ot: bool = True

    @model_validator(mode="after")
    def validate_business_rules(self):
        if self.nivel_combustible is not None and self.nivel_combustible not in FUEL_LEVELS:
            raise ValueError(f"nivel_combustible debe ser uno de: {', '.join(FUEL_LEVELS)}")
        return self


class ReceptionCancel(BaseModel):
    motivo: str = Field(min_length=5, max_length=2000)


class ReceptionPartySummary(BaseModel):
    id: int
    nombre: str
    model_config = ConfigDict(from_attributes=True)


class ReceptionVehicleSummary(BaseModel):
    id: int
    patente: str
    marca: str
    modelo: str
    kilometraje: int
    model_config = ConfigDict(from_attributes=True)


class ReceptionUserSummary(BaseModel):
    id: int
    nombre: str
    correo: str
    model_config = ConfigDict(from_attributes=True)


class ReceptionWorkOrderSummary(BaseModel):
    id: int
    numero_ot: str
    estado: str
    model_config = ConfigDict(from_attributes=True)


class ReceptionPhotoRead(BaseModel):
    id: int
    reception_id: int
    original_name: str | None
    content_type: str
    caption: str | None
    stage: str = "INICIAL"
    created_at: datetime
    url: str | None = None
    model_config = ConfigDict(from_attributes=True)


class ReceptionPhotoCreate(BaseModel):
    filename: str = Field(min_length=1, max_length=255)
    content_type: str = Field(min_length=5, max_length=100)
    data_base64: str = Field(min_length=1)
    caption: str | None = Field(default=None, max_length=500)
    stage: str = Field(default="INICIAL", pattern="^(INICIAL|PROCESO|FINAL)$")


class ReceptionRead(BaseModel):
    id: int
    numero: str
    cliente_id: int
    vehiculo_id: int
    recepcionista_id: int
    orden_trabajo_id: int | None
    estado: ReceptionStatus
    prioridad: ReceptionPriority
    motivo_ingreso: str
    kilometraje: int | None
    horometro: int | None
    nivel_combustible: str | None
    observaciones: str | None
    danos_visibles: str | None
    fecha_recepcion: datetime
    active: bool
    cliente: ReceptionPartySummary
    vehiculo: ReceptionVehicleSummary
    recepcionista: ReceptionUserSummary
    orden_trabajo: ReceptionWorkOrderSummary | None
    checklist: list[ReceptionChecklistRead]
    accesorios: list[ReceptionAccessoryRead]
    fotos: list[ReceptionPhotoRead] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)


class ReceptionListItem(BaseModel):
    id: int
    numero: str
    estado: ReceptionStatus
    prioridad: ReceptionPriority
    motivo_ingreso: str
    kilometraje: int | None
    horometro: int | None
    fecha_recepcion: datetime
    cliente: ReceptionPartySummary
    vehiculo: ReceptionVehicleSummary
    recepcionista: ReceptionUserSummary
    orden_trabajo: ReceptionWorkOrderSummary | None
    model_config = ConfigDict(from_attributes=True)
