from sqlalchemy import select
from sqlalchemy.orm import Session

from app.crud.base_crud import BaseCRUD
from app.models.repuesto import Repuesto


class RepuestoCRUD(BaseCRUD[Repuesto]):

    model = Repuesto

    def __init__(self, db: Session):
        super().__init__(db, Repuesto)

    def buscar(
        self,
        texto: str,
    ):

        stmt = (
            select(self.model)
            .where(
                self.model.descripcion.ilike(f"%{texto}%")
            )
        )

        return self.db.execute(stmt).scalars().all()