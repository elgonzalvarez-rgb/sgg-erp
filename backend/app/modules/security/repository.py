from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.modules.security.models import Permission, Role


class SecurityRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_roles(self) -> list[Role]:
        stmt = select(Role).options(selectinload(Role.permissions)).order_by(Role.name)
        return list(self.db.scalars(stmt).unique().all())

    def list_permissions(self) -> list[Permission]:
        stmt = select(Permission).order_by(Permission.module, Permission.code)
        return list(self.db.scalars(stmt).all())

    def get_role_by_code(self, code: str) -> Role | None:
        stmt = select(Role).options(selectinload(Role.permissions)).where(Role.code == code)
        return self.db.scalar(stmt)
