from datetime import datetime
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
