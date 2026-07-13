from collections.abc import Callable

from fastapi import Depends

from app.core.exceptions import ForbiddenException
from app.dependencies.auth import get_current_user
from app.models.usuario import Usuario


def get_permission_codes(user: Usuario) -> set[str]:
    if user.role is None or not user.role.active:
        return set()
    return {permission.code for permission in user.role.permissions}


def require_permissions(*required: str, require_all: bool = True) -> Callable:
    def dependency(user: Usuario = Depends(get_current_user)) -> Usuario:
        available = get_permission_codes(user)
        required_set = set(required)
        allowed = required_set.issubset(available) if require_all else bool(required_set & available)
        if not allowed:
            raise ForbiddenException(
                "No tienes permisos para realizar esta acción.",
                details={"required_permissions": sorted(required_set)},
            )
        return user

    return dependency
