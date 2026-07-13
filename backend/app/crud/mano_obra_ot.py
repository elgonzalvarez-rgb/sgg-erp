from sqlalchemy import select
from sqlalchemy.orm import Session

from app.crud.base_crud import BaseCRUD
from app.models.mano_obra_ot import ManoObraOT


class ManoObraOTCRUD(BaseCRUD[ManoObraOT]):

    model = ManoObraOT

    def __init__(self, db: Session):
        super().__init__(db, ManoObraOT)

    def obtener_por_ot(
        self,
        orden_id: int,
    ):

        stmt = (
            select(self.model)
            .where(self.model.orden_id == orden_id)
        )

        return self.db.execute(stmt).scalars().all()