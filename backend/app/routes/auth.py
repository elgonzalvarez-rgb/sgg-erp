from fastapi import APIRouter, Cookie, Depends, Request, Response
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.database.database import get_db
from app.dependencies.auth import get_current_user
from app.core.exceptions import UnauthorizedException
from app.models.usuario import Usuario
from app.schemas.auth import LoginRequest, TokenResponse, UsuarioSesion
from app.services.auth_service import AuthService
from app.modules.activity.service import ActivityService
from app.modules.security.session_service import SessionService

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/login", response_model=TokenResponse)
def login(datos: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)) -> TokenResponse:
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
    access_token, refresh_token = service.generar_sesion(usuario, request.headers.get("user-agent"), request.client.host if request.client else None)
    response.set_cookie("sgg_refresh", refresh_token, httponly=True, secure=request.url.scheme == "https", samesite="strict", max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS*86400, path="/auth")
    return TokenResponse(
        access_token=access_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        usuario=service.to_session(usuario),
    )


@router.get("/me", response_model=UsuarioSesion)
def obtener_sesion(usuario: Usuario = Depends(get_current_user)) -> UsuarioSesion:
    return AuthService.to_session(usuario)


@router.post("/refresh", response_model=TokenResponse)
def refresh_session(request: Request, response: Response, sgg_refresh: str | None = Cookie(default=None), db: Session = Depends(get_db)):
    if not sgg_refresh:
        raise UnauthorizedException("Sesión renovable no disponible.")
    rotated = SessionService(db).rotate(sgg_refresh)
    if rotated is None:
        raise UnauthorizedException("La sesión expiró o fue revocada.")
    user_id, access_token, new_refresh = rotated
    usuario = AuthService(db).autenticar_por_id(user_id)
    response.set_cookie("sgg_refresh", new_refresh, httponly=True, secure=request.url.scheme == "https", samesite="strict", max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS*86400, path="/auth")
    return TokenResponse(access_token=access_token, expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES*60, usuario=AuthService.to_session(usuario))


@router.post("/logout", status_code=204)
def logout(response: Response, sgg_refresh: str | None = Cookie(default=None), db: Session = Depends(get_db)):
    if sgg_refresh: SessionService(db).revoke_refresh(sgg_refresh)
    response.delete_cookie("sgg_refresh", path="/auth")


@router.post("/logout-all", status_code=204)
def logout_all(response: Response, usuario: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    SessionService(db).revoke_all(usuario.id); response.delete_cookie("sgg_refresh", path="/auth")
