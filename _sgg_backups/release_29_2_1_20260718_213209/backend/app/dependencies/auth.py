from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import UnauthorizedException
from app.core.security import decodificar_token
from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.security.models import Role
from app.modules.security.session_service import SessionService

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Usuario:
    if credentials is None:
        raise UnauthorizedException("Sesión no autenticada.")
    try:
        payload = decodificar_token(credentials.credentials)
        user_id = int(payload.get("sub", "0"))
        session_id = str(payload.get("sid", ""))
        if payload.get("type") != "access" or not session_id:
            raise ValueError("Sesión no revocable")
    except (ValueError, TypeError):
        raise UnauthorizedException("Token inválido o expirado.") from None

    stmt = (
        select(Usuario)
        .options(selectinload(Usuario.role).selectinload(Role.permissions))
        .where(Usuario.id == user_id)
    )
    usuario = db.scalar(stmt)
    if usuario is None or not usuario.activo:
        raise UnauthorizedException("Usuario inactivo o inexistente.")
    if usuario.role is None or not usuario.role.active:
        raise UnauthorizedException("El usuario no tiene un rol activo.")
    if not SessionService(db).active(session_id, usuario.id):
        raise UnauthorizedException("La sesión fue cerrada o revocada.")
    return usuario
