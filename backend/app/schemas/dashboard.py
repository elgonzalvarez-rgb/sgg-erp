from pydantic import BaseModel


class DashboardKPIs(BaseModel):
    clientes: int
    vehiculos: int
    ordenes_abiertas: int
    ordenes_cerradas: int
    mantenimientos_pendientes: int
    mantenimientos_vencidos: int
    facturacion_mes: float
    facturacion_anual: float