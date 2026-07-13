from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.security.dependencies import require_permissions
from app.modules.security.repository import SecurityRepository
from app.modules.security.schemas import PermissionRead, RoleRead

router = APIRouter(prefix="/security", tags=["Seguridad"])


@router.get("/roles", response_model=list[RoleRead])
def list_roles(
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("roles.view")),
):
    return SecurityRepository(db).list_roles()


@router.get("/permissions", response_model=list[PermissionRead])
def list_permissions(
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("roles.view")),
):
    return SecurityRepository(db).list_permissions()
