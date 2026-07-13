from sqlalchemy.orm import Session

from app.crud.orden_trabajo import OrdenTrabajoCRUD

from app.services.base_service import BaseService


class OrdenTrabajoService(BaseService):

    def __init__(self, db: Session):

        super().__init__(OrdenTrabajoCRUD(db))

        self.db = db

    # --------------------------
    # Consultas
    # --------------------------

    def obtener_por_cliente(self, cliente_id: int):

        return self.crud.obtener_por_cliente(cliente_id)

    def obtener_por_vehiculo(self, vehiculo_id: int):

        return self.crud.obtener_por_vehiculo(vehiculo_id)

    def obtener_por_estado(self, estado: str):

        return self.crud.obtener_por_estado(estado)

    def obtener_abiertas(self):

        return self.crud.obtener_abiertas()

    # --------------------------
    # Cerrar OT
    # --------------------------

    def cerrar_ot(self, orden_id: int):

        orden = self.crud.obtener(orden_id)

        if orden is None:

            raise ValueError("Orden de trabajo no encontrada.")

        orden.estado = "CERRADA"

        self.db.commit()

        self.db.refresh(orden)

        return orden