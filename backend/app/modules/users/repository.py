from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.usuario import Usuario
from app.modules.security.models import Role


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(
        self,
        *,
        query: str | None = None,
        role_code: str | None = None,
        active: bool | None = None,
    ) -> list[Usuario]:
        stmt = (
            select(Usuario)
            .options(selectinload(Usuario.role))
            .join(Role, Usuario.role_id == Role.id)
            .order_by(Usuario.nombre)
        )
        if query:
            term = f"%{query.strip().lower()}%"
            stmt = stmt.where(
                or_(
                    func.lower(Usuario.nombre).like(term),
                    func.lower(Usuario.correo).like(term),
                )
            )
        if role_code:
            stmt = stmt.where(func.upper(Role.code) == role_code.strip().upper())
        if active is not None:
            stmt = stmt.where(Usuario.activo.is_(active))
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
