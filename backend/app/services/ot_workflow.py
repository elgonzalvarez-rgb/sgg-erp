from sqlalchemy.orm import Session

from app.services.orden_trabajo_service import OrdenTrabajoService
from app.services.recepcion_ot_service import RecepcionOTService
from app.services.historial_ot_service import HistorialOTService
from app.services.repuesto_ot_service import RepuestoOTService
from app.services.mano_obra_ot_service import ManoObraOTService
from app.services.servicio_ot_service import ServicioOTService
from app.services.factura_service import FacturaService


class OTWorkflow:

    def __init__(self, db: Session):

        self.db = db

        self.orden_service = OrdenTrabajoService(db)
        self.recepcion_service = RecepcionOTService(db)
        self.historial_service = HistorialOTService(db)
        self.repuesto_service = RepuestoOTService(db)
        self.mano_obra_service = ManoObraOTService(db)
        self.servicio_service = ServicioOTService(db)
        self.factura_service = FacturaService(db)

    # =====================================================
    # CREAR ORDEN COMPLETA
    # =====================================================

    def crear_orden(self, datos):

        orden = self.orden_service.crear(datos)

        self.historial_service.registrar_evento(
            orden_id=orden.id,
            usuario_id=None,
            accion="ORDEN CREADA",
            descripcion="La orden fue creada correctamente."
        )

        return orden

    # =====================================================
    # CERRAR ORDEN
    # =====================================================

    def cerrar_orden(self, orden_id: int):

        orden = self.orden_service.obtener(orden_id)

        if orden is None:
            raise ValueError("Orden no encontrada.")

        orden.estado = "CERRADA"

        self.orden_service.crud.update()

        self.historial_service.registrar_evento(
            orden_id=orden.id,
            usuario_id=None,
            accion="ORDEN CERRADA",
            descripcion="La OT fue cerrada."
        )

        return self.orden_service.crud.refresh(orden)