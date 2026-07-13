from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.security import crear_token, verificar_password
from app.models.usuario import Usuario


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def autenticar(self, correo: str, password: str) -> Usuario | None:
        stmt = select(Usuario).where(func.lower(Usuario.correo) == correo.lower())
        usuario = self.db.scalar(stmt)

        if usuario is None or not usuario.activo:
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
                "rol": usuario.rol,
            }
        )
