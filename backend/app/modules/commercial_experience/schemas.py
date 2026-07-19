from datetime import date, datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field


class CommercialSummary(BaseModel):
    total_clientes: int = 0
    clientes_activos: int = 0
    cotizaciones_abiertas: int = 0
    cotizaciones_aprobadas: int = 0
    monto_cotizado: Decimal = Decimal("0")
    ordenes_pendientes_entrega: int = 0
    notificaciones_pendientes: int = 0


class CustomerTimelineItem(BaseModel):
    tipo: str
    titulo: str
    descripcion: str | None = None
    fecha: datetime | None = None
    estado: str | None = None
    referencia_id: int | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class CustomerPortalSnapshot(BaseModel):
    cliente_id: int
    nombre: str
    rut: str | None = None
    correo: str | None = None
    telefono: str | None = None
    vehiculos: list[dict[str, Any]] = Field(default_factory=list)
    ordenes: list[dict[str, Any]] = Field(default_factory=list)
    cotizaciones: list[dict[str, Any]] = Field(default_factory=list)
    timeline: list[CustomerTimelineItem] = Field(default_factory=list)


class NotificationPreviewRequest(BaseModel):
    cliente_id: int
    tipo: str = "WHATSAPP"
    evento: str
    referencia_id: int | None = None


class NotificationPreviewResponse(BaseModel):
    canal: str
    destinatario: str | None = None
    mensaje: str
    listo_para_envio: bool = False


class ProfitabilityCostsUpdate(BaseModel):
    costo_mano_obra_real: float = Field(ge=0, le=100000000000)
    otros_costos_reales: float = Field(default=0, ge=0, le=100000000000)


class ProfitabilityOrderRead(BaseModel):
    work_order_id: int
    numero_ot: str
    cliente: str
    estado: str
    ingreso: Decimal = Decimal("0")
    costo_repuestos: Decimal = Decimal("0")
    costo_mano_obra: Decimal = Decimal("0")
    otros_costos: Decimal = Decimal("0")
    costo_total: Decimal = Decimal("0")
    margen: Decimal = Decimal("0")
    margen_porcentaje: float = 0
    cierre_financiero: str = "PENDIENTE"


class ProfitabilitySummary(BaseModel):
    ingreso_total: Decimal = Decimal("0")
    costo_total: Decimal = Decimal("0")
    margen_total: Decimal = Decimal("0")
    margen_porcentaje: float = 0
    ordenes_rentables: int = 0
    ordenes_con_perdida: int = 0
    ordenes: list[ProfitabilityOrderRead] = Field(default_factory=list)


class PortalAccessCreate(BaseModel):
    cliente_id: int = Field(gt=0)
    vigencia_horas: int = Field(default=168, ge=1, le=720)


class PortalAccessRead(BaseModel):
    cliente_id: int
    token: str
    vigencia_horas: int
    path: str


class PreventivePlanUpdate(BaseModel):
    frecuencia_meses: int = Field(ge=1, le=60)
    fecha_ultima_visita: date | None = None
    proxima_visita: date
    ubicacion_equipo: str | None = Field(default=None, max_length=250)
    direccion_equipo: str | None = Field(default=None, max_length=250)
    contacto_responsable: str | None = Field(default=None, max_length=150)


class PreventiveVisitComplete(BaseModel):
    fecha_visita: date
    observaciones: str | None = Field(default=None, max_length=2000)


class PreventivePlanRead(BaseModel):
    vehicle_id: int
    codigo: str
    activo: str
    cliente: str
    tipo: str
    frecuencia_meses: int
    fecha_ultima_visita: date | None = None
    proxima_visita: date | None = None
    dias_restantes: int | None = None
    estado: str
    ubicacion: str | None = None
    direccion: str | None = None
    responsable: str | None = None


class SubscriptionUpdate(BaseModel):
    plan_code: str = Field(pattern="^(STARTER|PROFESIONAL|PREMIUM|ENTERPRISE)$")
    status: str = Field(default="ACTIVO", pattern="^(ACTIVO|PILOTO|SUSPENDIDO|VENCIDO)$")
    company_name: str | None = Field(default=None, max_length=180)
    contract_number: str | None = Field(default=None, max_length=80)
    expires_at: date | None = None


class SubscriptionRead(BaseModel):
    plan_code: str
    plan_name: str
    status: str
    company_name: str | None = None
    contract_number: str | None = None
    expires_at: date | None = None
    max_users: int
    active_users: int
    available_users: int
    price_monthly_clp: int
    features: list[str] = Field(default_factory=list)


class PermanentPortalCreate(BaseModel):
    cliente_id: int = Field(gt=0)


class PermanentPortalRead(BaseModel):
    cliente_id: int
    token: str
    path: str
    active: bool = True


class PortalQuoteDecision(BaseModel):
    decision: str = Field(pattern="^(APROBADA|RECHAZADA)$")
    customer_name: str = Field(min_length=2, max_length=150)
    comment: str | None = Field(default=None, max_length=1000)


class CommunicationCreate(BaseModel):
    cliente_id: int = Field(gt=0)
    channel: str = Field(pattern="^(WHATSAPP|EMAIL|TELEFONO|PORTAL)$")
    event: str = Field(min_length=2, max_length=80)
    message: str = Field(min_length=2, max_length=2000)
    reference_type: str | None = Field(default=None, max_length=50)
    reference_id: int | None = None
