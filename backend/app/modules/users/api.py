from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.security.dependencies import require_permissions
from app.modules.users.schemas import UserCreate, UserRead, UserUpdate
from app.modules.users.service import UserService

router = APIRouter(prefix="/usuarios", tags=["Usuarios"])


@router.get("/", response_model=list[UserRead])
def list_users(
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("users.view")),
):
    return UserService(db).list()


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
