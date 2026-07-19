from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.database.database import get_db
from app.dependencies.auth import get_current_user
from app.core.exceptions import UnauthorizedException
from app.models.usuario import Usuario
from app.schemas.auth import LoginRequest, TokenResponse, UsuarioSesion
from app.services.auth_service import AuthService
from app.modules.activity.service import ActivityService

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/login", response_model=TokenResponse)
def login(datos: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    service = AuthService(db)
    usuario = service.autenticar(datos.correo, datos.password)
    if usuario is None:
        ActivityService(db).record(
            entity_type="auth",
            entity_id=0,
            action="LOGIN_FAILED",
            description="Intento de acceso rechazado.",
            details={"correo": str(datos.correo).lower()},
        )
        db.commit()
        raise UnauthorizedException("Correo o contraseña incorrectos.")
    ActivityService(db).record(
        entity_type="auth",
        entity_id=usuario.id,
        action="LOGIN_SUCCESS",
        current_user=usuario,
        description="Inicio de sesión correcto.",
    )
    db.commit()
    return TokenResponse(
        access_token=service.generar_access_token(usuario),
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        usuario=service.to_session(usuario),
    )


@router.get("/me", response_model=UsuarioSesion)
def obtener_sesion(usuario: Usuario = Depends(get_current_user)) -> UsuarioSesion:
    return AuthService.to_session(usuario)
