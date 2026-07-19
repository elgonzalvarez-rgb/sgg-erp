from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.modules.work_orders.constants import WorkOrderStatus


class PartySummary(BaseModel):
    id: int
    nombre: str
    rut: str | None = None
    model_config = ConfigDict(from_attributes=True)


class VehicleSummary(BaseModel):
    id: int
    patente: str
    marca: str
    modelo: str
    kilometraje: int
    model_config = ConfigDict(from_attributes=True)


class UserSummary(BaseModel):
    id: int
    nombre: str
    correo: str
    model_config = ConfigDict(from_attributes=True)


class WorkOrderHistoryRead(BaseModel):
    id: int
    accion: str
    estado_anterior: str | None
    estado_nuevo: str | None
    comentario: str | None
    fecha: datetime
    usuario: UserSummary | None
    model_config = ConfigDict(from_attributes=True)


class LaborRead(BaseModel):
    id: int
    descripcion: str
    horas: float
    valor_hora: float
    subtotal: float
    mecanico: UserSummary
    model_config = ConfigDict(from_attributes=True)


class PartRead(BaseModel):
    id: int
    descripcion: str | None
    cantidad: float
    precio: float
    total: float
    model_config = ConfigDict(from_attributes=True)


class WorkOrderListItem(BaseModel):
    id: int
    numero_ot: str
    estado: str
    prioridad: str
    descripcion: str | None
    diagnostico: str | None
    kilometraje: int | None
    fecha_ingreso: datetime
    fecha_salida: datetime | None
    subtotal: float
    iva: float
    descuento: float
    total: float
    cliente: PartySummary
    vehiculo: VehicleSummary
    mecanico: UserSummary | None
    presupuesto_estado: str | None = None
    modalidad_operacion: str = "SERVICIO_COMERCIAL"
    recepcion_id: int | None = None
    model_config = ConfigDict(from_attributes=True)


class WorkOrderRead(WorkOrderListItem):
    combustible: str | None
    observaciones: str | None
    created_at: datetime
    updated_at: datetime
    historial: list[WorkOrderHistoryRead] = Field(default_factory=list)
    mano_obra: list[LaborRead] = Field(default_factory=list)
    repuestos: list[PartRead] = Field(default_factory=list)


class WorkOrderAssignMechanic(BaseModel):
    mecanico_id: int | None = Field(default=None, gt=0)
    comentario: str | None = Field(default=None, max_length=1000)

    @field_validator("comentario")
    @classmethod
    def normalize_comment(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        return normalized or None


class WorkOrderChangeStatus(BaseModel):
    estado: WorkOrderStatus
    comentario: str | None = Field(default=None, max_length=1000)

    @field_validator("comentario")
    @classmethod
    def normalize_status_comment(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        return normalized or None


class WorkOrderDiagnosisUpdate(BaseModel):
    diagnostico: str = Field(min_length=3, max_length=4000)
    observaciones: str | None = Field(default=None, max_length=4000)

    @field_validator("diagnostico")
    @classmethod
    def normalize_diagnosis(cls, value: str) -> str:
        normalized = value.strip()
        if len(normalized) < 3:
            raise ValueError("El diagnóstico debe contener al menos 3 caracteres.")
        return normalized

    @field_validator("observaciones")
    @classmethod
    def normalize_observations(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        return normalized or None


class MechanicListItem(BaseModel):
    id: int
    nombre: str
    correo: str
    activo: bool
    model_config = ConfigDict(from_attributes=True)


class LaborCreate(BaseModel):
    mecanico_id: int = Field(gt=0)
    descripcion: str = Field(min_length=3, max_length=250)
    horas: float = Field(gt=0, le=1000)
    valor_hora: float = Field(ge=0, le=100000000)

    @field_validator("descripcion")
    @classmethod
    def normalize_description(cls, value: str) -> str:
        return value.strip()


class PartCreate(BaseModel):
    repuesto_id: int | None = Field(default=None, gt=0)
    reservation_id: int | None = Field(default=None, gt=0)
    descripcion: str = Field(min_length=2, max_length=500)
    cantidad: float = Field(gt=0, le=100000)
    precio: float = Field(ge=0, le=1000000000)

    @field_validator("descripcion")
    @classmethod
    def normalize_description(cls, value: str) -> str:
        return value.strip()


class DiscountUpdate(BaseModel):
    descuento: float = Field(ge=0, le=1000000000)



class WorkOrderTransitionRead(BaseModel):
    current_status: str
    allowed_statuses: list[str] = Field(default_factory=list)
    terminal: bool
    editable: bool
    comment_required_statuses: list[str] = Field(default_factory=list)
    requirements: dict[str, list[str]] = Field(default_factory=dict)


class ExecutionComment(BaseModel):
    comentario: str | None = Field(default=None, max_length=1000)

    @field_validator("comentario")
    @classmethod
    def normalize_execution_comment(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        return normalized or None


class TechnicalLogCreate(BaseModel):
    comentario: str = Field(min_length=3, max_length=1000)

    @field_validator("comentario")
    @classmethod
    def normalize_technical_log(cls, value: str) -> str:
        return value.strip()


class ExecutionSessionRead(BaseModel):
    id: int
    estado: str
    iniciado_en: datetime
    pausado_en: datetime | None
    finalizado_en: datetime | None
    segundos_acumulados: int
    segundos_totales: int
    comentario: str | None
    mecanico: UserSummary
    iniciado_por: UserSummary
    model_config = ConfigDict(from_attributes=True)


class ExecutionSummaryRead(BaseModel):
    active: ExecutionSessionRead | None
    sessions: list[ExecutionSessionRead] = Field(default_factory=list)
    total_seconds: int = 0


class TechnicalClosureUpdate(BaseModel):
    checklist: dict[str, bool] = Field(default_factory=dict)
    resultado: str = Field(min_length=3, max_length=60)
    trabajo_realizado: str = Field(min_length=3, max_length=4000)
    recomendaciones: str | None = Field(default=None, max_length=4000)
    pendientes: str | None = Field(default=None, max_length=4000)
    recibido_por: str | None = Field(default=None, max_length=200)


class TechnicalClosureReview(BaseModel):
    comentario: str | None = Field(default=None, max_length=2000)


class TechnicalClosureReopen(BaseModel):
    motivo: str = Field(min_length=8, max_length=2000)


class TechnicalClosureRead(BaseModel):
    checklist: dict[str, bool] = Field(default_factory=dict)
    resultado: str | None = None
    trabajo_realizado: str | None = None
    recomendaciones: str | None = None
    pendientes: str | None = None
    recibido_por: str | None = None
    estado: str = "BORRADOR"
    enviado_en: datetime | None = None
    revisado_en: datetime | None = None
    comentario_supervisor: str | None = None
    fotos_finales: int = 0
    bloqueado: bool = False


class FinancialClosureUpdate(BaseModel):
    monto_pagado: float = Field(ge=0, le=100000000000)
    forma_pago: str = Field(min_length=2, max_length=60)
    documento_pago: str | None = Field(default=None, max_length=120)
    observaciones: str | None = Field(default=None, max_length=2000)


class FinancialClosureReview(BaseModel):
    motivo: str = Field(min_length=8, max_length=2000)


class FinancialClosureRead(BaseModel):
    estado: str = "PENDIENTE"
    subtotal: float = 0
    descuento: float = 0
    iva: float = 0
    total: float = 0
    monto_pagado: float = 0
    saldo: float = 0
    forma_pago: str | None = None
    documento_pago: str | None = None
    observaciones: str | None = None
    cerrada_en: datetime | None = None
    cerrada_por: UserSummary | None = None
    bloqueado: bool = False
