from sqlalchemy.orm import Session

from app.crud.repuesto_ot import RepuestoOTCRUD
from app.services.base_service import BaseService


class RepuestoOTService(BaseService):

    def __init__(self, db: Session):
        super().__init__(RepuestoOTCRUD(db))

    def obtener_por_ot(
        self,
        orden_id: int,
    ):
        return self.crud.obtener_por_ot(orden_id)