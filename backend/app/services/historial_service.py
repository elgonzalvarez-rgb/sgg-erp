from sqlalchemy.orm import Session

from app.crud.historial_ot import HistorialOTCRUD
from app.models.historial_ot import HistorialOT
from app.services.base_service import BaseService


class HistorialOTService(BaseService):

    def __init__(self, db: Session):
        super().__init__(HistorialOTCRUD(db))

    def registrar(
        self,
        orden_id: int,
        descripcion: str,
    ):

        historial = HistorialOT(
            orden_id=orden_id,
            descripcion=descripcion,
        )

        return self.create(historial)

    def obtener_por_ot(self, orden_id: int):

        return self.crud.obtener_por_ot(orden_id)