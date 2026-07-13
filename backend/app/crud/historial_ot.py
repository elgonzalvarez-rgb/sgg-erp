from sqlalchemy import select
from sqlalchemy.orm import Session

from app.crud.base_crud import BaseCRUD
from app.models.historial_ot import HistorialOT


class HistorialOTCRUD(BaseCRUD[HistorialOT]):

    model = HistorialOT

    def __init__(self, db: Session):
        super().__init__(db, HistorialOT)

    def obtener_por_ot(
        self,
        orden_id: int,
    ):

        stmt = (
            select(self.model)
            .where(self.model.orden_id == orden_id)
            .order_by(self.model.fecha.desc())
        )

        return self.db.execute(stmt).scalars().all()