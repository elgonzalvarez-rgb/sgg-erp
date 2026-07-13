from sqlalchemy.orm import Session

from app.crud.recepcion_ot import RecepcionOTCRUD
from app.services.base_service import BaseService


class RecepcionOTService(BaseService):

    def __init__(self, db: Session):
        super().__init__(RecepcionOTCRUD(db))

    def obtener_por_ot(self, orden_id: int):
        return self.crud.obtener_por_ot(orden_id)