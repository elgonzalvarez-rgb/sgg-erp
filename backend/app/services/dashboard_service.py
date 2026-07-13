from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.cliente import Cliente
from app.models.vehiculo import Vehiculo
from app.models.orden_trabajo import OrdenTrabajo


class DashboardService:

    def __init__(self, db: Session):
        self.db = db

    def obtener_kpis(self):

        clientes = (
            self.db.query(func.count(Cliente.id))
            .scalar()
            or 0
        )

        vehiculos = (
            self.db.query(func.count(Vehiculo.id))
            .scalar()
            or 0
        )

        ordenes_abiertas = (
            self.db.query(func.count(OrdenTrabajo.id))
            .filter(OrdenTrabajo.estado == "ABIERTA")
            .scalar()
            or 0
        )

        ordenes_cerradas = (
            self.db.query(func.count(OrdenTrabajo.id))
            .filter(OrdenTrabajo.estado == "CERRADA")
            .scalar()
            or 0
        )

        return {

            "clientes": clientes,

            "vehiculos": vehiculos,

            "ordenes_abiertas": ordenes_abiertas,

            "ordenes_cerradas": ordenes_cerradas,

            "mantenimientos_pendientes": 0,

            "mantenimientos_vencidos": 0,

            "facturacion_mes": 0.0,

            "facturacion_anual": 0.0,

        }