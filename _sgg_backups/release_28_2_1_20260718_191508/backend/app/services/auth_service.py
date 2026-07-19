from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.security import crear_token, verificar_password
from app.models.usuario import Usuario
from app.modules.security.models import Role
from app.schemas.auth import RoleSession, UsuarioSesion
from app.modules.security.session_service import SessionService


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

    def autenticar_por_id(self, user_id: int) -> Usuario:
        usuario=self.db.scalar(select(Usuario).options(selectinload(Usuario.role).selectinload(Role.permissions)).where(Usuario.id==user_id,Usuario.activo.is_(True)))
        if usuario is None or usuario.role is None or not usuario.role.active:
            from app.core.exceptions import UnauthorizedException
            raise UnauthorizedException("Usuario inactivo o inexistente.")
        return usuario

    def generar_sesion(self, usuario: Usuario, user_agent: str | None = None, ip: str | None = None) -> tuple[str, str]:
        return SessionService(self.db).create(usuario.id, user_agent, ip)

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
