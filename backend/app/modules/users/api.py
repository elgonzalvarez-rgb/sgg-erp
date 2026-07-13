from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.security.dependencies import require_permissions
from app.modules.users.schemas import (
    UserCreate,
    UserPasswordReset,
    UserRead,
    UserStatusUpdate,
    UserUpdate,
)
from app.modules.users.service import UserService

router = APIRouter(prefix="/usuarios", tags=["Usuarios"])


@router.get("/", response_model=list[UserRead])
def list_users(
    q: str | None = Query(default=None, max_length=100),
    role_code: str | None = Query(default=None, max_length=40),
    active: bool | None = Query(default=None),
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("users.view")),
):
    return UserService(db).list(query=q, role_code=role_code, active=active)


@router.get("/{user_id}", response_model=UserRead)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("users.view")),
):
    return UserService(db).get(user_id)


@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(
    data: UserCreate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("users.create")),
):
    return UserService(db).create(data)


@router.put("/{user_id}", response_model=UserRead)
def update_user(
    user_id: int,
    data: UserUpdate,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("users.update")),
):
    return UserService(db).update(user_id, data)


@router.patch("/{user_id}/status", response_model=UserRead)
def update_user_status(
    user_id: int,
    data: UserStatusUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permissions("users.deactivate")),
):
    return UserService(db).change_status(
        user_id,
        data.active,
        current_user_id=current_user.id,
    )


@router.post("/{user_id}/reset-password", status_code=status.HTTP_204_NO_CONTENT)
def reset_user_password(
    user_id: int,
    data: UserPasswordReset,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("users.update")),
):
    UserService(db).reset_password(user_id, data.new_password)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
