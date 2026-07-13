from sqlalchemy import select
from sqlalchemy.orm import Session

from app.crud.base_crud import BaseCRUD
from app.models.factura import Factura


class FacturaCRUD(BaseCRUD[Factura]):

    model = Factura

    def __init__(self, db: Session):
        super().__init__(db, Factura)

    def obtener_por_ot(
        self,
        orden_id: int,
    ):

        stmt = (
            select(self.model)
            .where(self.model.orden_id == orden_id)
        )

        return self.db.execute(stmt).scalar_one_or_none()