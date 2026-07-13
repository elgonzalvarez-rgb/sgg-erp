from sqlalchemy.orm import Session

from app.crud.mano_obra_ot import ManoObraOTCRUD
from app.services.base_service import BaseService


class ManoObraOTService(BaseService):

    def __init__(self, db: Session):
        super().__init__(ManoObraOTCRUD(db))

    def obtener_por_ot(self, orden_id: int):
        return self.crud.obtener_por_ot(orden_id)