from sqlalchemy.orm import Session

from app.crud.vehiculo import VehiculoCRUD
from app.services.base_service import BaseService


class VehiculoService(BaseService):

    def __init__(self, db: Session):
        super().__init__(VehiculoCRUD(db))

    def obtener_por_patente(self, patente: str):
        return self.crud.obtener_por_patente(patente)

    def obtener_por_cliente(self, cliente_id: int):
        return self.crud.obtener_por_cliente(cliente_id)