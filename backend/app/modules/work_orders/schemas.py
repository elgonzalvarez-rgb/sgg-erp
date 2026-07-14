from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.modules.work_orders.constants import WorkOrderStatus


class PartySummary(BaseModel):
    id: int
    nombre: str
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
    model_config = ConfigDict(from_attributes=True)


class WorkOrderRead(WorkOrderListItem):
    combustible: str | None
    observaciones: str | None
    created_at: datetime
    updated_at: datetime
    historial: list[WorkOrderHistoryRead] = Field(default_factory=list)


class WorkOrderAssignMechanic(BaseModel):
    mecanico_id: int | None = Field(default=None, gt=0)
    comentario: str | None = Field(default=None, max_length=1000)


class WorkOrderChangeStatus(BaseModel):
    estado: WorkOrderStatus
    comentario: str | None = Field(default=None, max_length=1000)


class WorkOrderDiagnosisUpdate(BaseModel):
    diagnostico: str = Field(min_length=3, max_length=4000)
    observaciones: str | None = Field(default=None, max_length=4000)


class MechanicListItem(BaseModel):
    id: int
    nombre: str
    correo: str
    activo: bool
    model_config = ConfigDict(from_attributes=True)
