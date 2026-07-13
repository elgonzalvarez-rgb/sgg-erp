from sqlalchemy import select
from sqlalchemy.orm import Session

from app.crud.base_crud import BaseCRUD
from app.models.usuario import Usuario


class UsuarioCRUD(BaseCRUD[Usuario]):

    model = Usuario

    def __init__(self, db: Session):
        super().__init__(db, Usuario)

    def obtener_por_email(
        self,
        email: str,
    ):

        stmt = (
            select(self.model)
            .where(self.model.email == email)
        )

        return self.db.execute(stmt).scalar_one_or_none()