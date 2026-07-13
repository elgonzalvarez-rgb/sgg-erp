from sqlalchemy.orm import Session

from app.crud.servicio_ot import ServicioOTCRUD
from app.services.base_service import BaseService


class ServicioOTService(BaseService):

    def __init__(self, db: Session):
        super().__init__(ServicioOTCRUD(db))

    def obtener_por_ot(self, orden_id: int):
        return self.crud.obtener_por_ot(orden_id)