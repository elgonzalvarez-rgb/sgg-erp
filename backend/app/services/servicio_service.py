from sqlalchemy.orm import Session

from app.services.base_service import BaseService

from app.crud.servicios_ot import ServicioOTCRUD

from app.services.historial_service import HistorialService


class ServicioService(BaseService):

    def __init__(self, db: Session):

        crud = ServicioOTCRUD(db)

        super().__init__(crud)

        self.historial = HistorialService(db)

    ####################################################################
    # CONSULTAS
    ####################################################################

    def obtener_por_ot(
        self,
        ot_id: int,
    ):

        return self.crud.obtener_por_ot(ot_id)

    ####################################################################
    # CREAR
    ####################################################################

    def agregar(
        self,
        servicio,
    ):

        nuevo = self.crud.create(servicio)

        self.historial.registrar(

            servicio.orden_trabajo_id,

            "Se agregó un servicio"

        )

        return nuevo

    ####################################################################
    # CALCULOS
    ####################################################################

    def subtotal_ot(
        self,
        ot_id,
    ):

        return self.crud.subtotal_ot(ot_id)