from sqlalchemy.orm import Session

from app.crud.factura import FacturaCRUD
from app.services.base_service import BaseService


class FacturaService(BaseService):

    def __init__(self, db: Session):
        super().__init__(FacturaCRUD(db))

    def obtener_por_ot(self, orden_id: int):
        return self.crud.obtener_por_ot(orden_id)