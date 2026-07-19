from sqlalchemy.orm import Session

from app.crud.repuesto import RepuestoCRUD
from app.services.base_service import BaseService


class RepuestoService(BaseService):

    def __init__(self, db: Session):
        super().__init__(RepuestoCRUD(db))

    def buscar_codigo(self, codigo: str):
        return self.crud.buscar_codigo(codigo)

    def buscar_nombre(self, nombre: str):
        return self.crud.buscar_nombre(nombre)

    def obtener_stock_bajo(self):
        return self.crud.obtener_stock_bajo()

    def actualizar_stock(self, repuesto_id: int, cantidad: int):
        return self.crud.actualizar_stock(repuesto_id, cantidad)