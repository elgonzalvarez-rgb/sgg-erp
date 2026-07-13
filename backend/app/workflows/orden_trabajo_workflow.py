from app.services.orden_trabajo_service import OrdenTrabajoService


class OrdenTrabajoWorkflow:
    """Orquesta las transiciones principales de una orden de trabajo."""

    def __init__(self, db):
        self.db = db
        self.service = OrdenTrabajoService(db)

    def crear(self, datos):
        return self.service.crear(datos)

    def iniciar(self, ot_id: int):
        return self.service.cambiar_estado(ot_id, "EN_PROCESO")

    def pausar(self, ot_id: int):
        return self.service.cambiar_estado(ot_id, "PAUSADA")

    def reanudar(self, ot_id: int):
        return self.service.cambiar_estado(ot_id, "EN_PROCESO")

    def terminar(self, ot_id: int):
        return self.service.cambiar_estado(ot_id, "TERMINADA")

    def cerrar(self, ot_id: int):
        return self.service.cerrar(ot_id)
