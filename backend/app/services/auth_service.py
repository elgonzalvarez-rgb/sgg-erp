from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.security import crear_token, verificar_password
from app.models.usuario import Usuario
from app.modules.security.models import Role
from app.schemas.auth import RoleSession, UsuarioSesion


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def autenticar(self, correo: str, password: str) -> Usuario | None:
        stmt = (
            select(Usuario)
            .options(selectinload(Usuario.role).selectinload(Role.permissions))
            .where(func.lower(Usuario.correo) == correo.lower())
        )
        usuario = self.db.scalar(stmt)
        if usuario is None or not usuario.activo or usuario.role is None or not usuario.role.active:
            return None
        if not verificar_password(password, usuario.password):
            return None
        usuario.ultimo_login = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(usuario)
        return usuario

    @staticmethod
    def generar_access_token(usuario: Usuario) -> str:
        return crear_token(
            {
                "sub": str(usuario.id),
                "correo": usuario.correo,
                "role": usuario.role.code,
            }
        )

    @staticmethod
    def to_session(usuario: Usuario) -> UsuarioSesion:
        return UsuarioSesion(
            id=usuario.id,
            nombre=usuario.nombre,
            correo=usuario.correo,
            activo=usuario.activo,
            role=RoleSession(id=usuario.role.id, code=usuario.role.code, name=usuario.role.name),
            permissions=sorted(permission.code for permission in usuario.role.permissions),
        )
