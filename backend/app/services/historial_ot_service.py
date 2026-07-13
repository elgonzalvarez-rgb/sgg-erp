from sqlalchemy.orm import Session

from app.crud.historial_ot import HistorialOTCRUD
from app.services.base_service import BaseService


class HistorialOTService(BaseService):

    def __init__(self, db: Session):
        super().__init__(HistorialOTCRUD(db))

    def obtener_por_ot(
        self,
        orden_id: int,
    ):
        return self.crud.obtener_por_ot(orden_id)