from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.usuario import Usuario
from app.modules.security.models import Role


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(self) -> list[Usuario]:
        stmt = select(Usuario).options(selectinload(Usuario.role)).order_by(Usuario.nombre)
        return list(self.db.scalars(stmt).all())

    def get(self, user_id: int) -> Usuario | None:
        stmt = (
            select(Usuario)
            .options(selectinload(Usuario.role).selectinload(Role.permissions))
            .where(Usuario.id == user_id)
        )
        return self.db.scalar(stmt)

    def get_by_email(self, email: str) -> Usuario | None:
        stmt = select(Usuario).where(func.lower(Usuario.correo) == email.lower())
        return self.db.scalar(stmt)

    def add(self, user: Usuario) -> Usuario:
        self.db.add(user)
        self.db.flush()
        self.db.refresh(user)
        return user

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()
