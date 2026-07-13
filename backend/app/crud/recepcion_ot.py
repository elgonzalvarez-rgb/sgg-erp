from sqlalchemy import select
from sqlalchemy.orm import Session

from app.crud.base_crud import BaseCRUD
from app.models.recepcion_ot import RecepcionOT


class RecepcionOTCRUD(BaseCRUD[RecepcionOT]):

    model = RecepcionOT

    def __init__(self, db: Session):
        super().__init__(db, RecepcionOT)

    def obtener_por_ot(
        self,
        orden_id: int,
    ):

        stmt = (
            select(self.model)
            .where(self.model.orden_id == orden_id)
        )

        return self.db.execute(stmt).scalar_one_or_none()