from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.config.settings import settings
from app.core.exceptions import UnauthorizedException
from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.security.constants import PermissionCode
from app.modules.security.dependencies import (
    get_current_user_with_permissions,
    require_permission,
)
from app.modules.usuarios.schemas import (
    LoginRequest,
    TokenResponse,
    UserCreate,
    UserRead,
    UserSession,
    UserUpdate,
)
from app.modules.usuarios.service import UserService


auth_router = APIRouter(prefix="/auth", tags=["Autenticación"])
users_router = APIRouter(prefix="/usuarios", tags=["Usuarios"])


def _read(usuario: Usuario) -> UserRead:
    return UserRead(
        id=usuario.id,
        nombre=usuario.nombre,
        correo=usuario.correo,
        activo=usuario.activo,
        role_code=usuario.role.code if usuario.role else usuario.rol.upper(),
        role_name=usuario.role.name if usuario.role else usuario.rol,
        created_at=usuario.created_at,
        updated_at=usuario.updated_at,
        ultimo_login=usuario.ultimo_login,
    )


@auth_router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    service = UserService(db)
    usuario = service.authenticate(data.correo, data.password)
    if usuario is None:
        raise UnauthorizedException("Correo o contraseña incorrectos.")

    return TokenResponse(
        access_token=service.access_token(usuario),
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        usuario=service.session(usuario),
    )


@auth_router.get("/me", response_model=UserSession)
def me(
    usuario: Usuario = Depends(get_current_user_with_permissions),
) -> UserSession:
    return UserService.session(usuario)


@users_router.get("/", response_model=list[UserRead])
def list_users(
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission(PermissionCode.USERS_VIEW)),
):
    return [_read(item) for item in UserService(db).list()]


@users_router.get("/{user_id}", response_model=UserRead)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission(PermissionCode.USERS_VIEW)),
):
    return _read(UserService(db).get(user_id))


@users_router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(
    data: UserCreate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission(PermissionCode.USERS_CREATE)),
):
    return _read(UserService(db).create(data))


@users_router.put("/{user_id}", response_model=UserRead)
def update_user(
    user_id: int,
    data: UserUpdate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission(PermissionCode.USERS_UPDATE)),
):
    return _read(UserService(db).update(user_id, data))
