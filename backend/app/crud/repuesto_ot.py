from sqlalchemy import select
from sqlalchemy.orm import Session

from app.crud.base_crud import BaseCRUD
from app.models.repuesto_ot import RepuestoOT


class RepuestoOTCRUD(BaseCRUD[RepuestoOT]):

    model = RepuestoOT

    def __init__(self, db: Session):
        super().__init__(db, RepuestoOT)

    def obtener_por_ot(
        self,
        orden_id: int,
    ):

        stmt = (
            select(self.model)
            .where(self.model.orden_id == orden_id)
        )

        return self.db.execute(stmt).scalars().all()