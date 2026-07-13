from fastapi import Depends, HTTPException, status

from app.dependencies.auth import get_current_user


def require_roles(*roles):

    def verificar(usuario=Depends(get_current_user)):

        if usuario.rol not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tiene permisos."
            )

        return usuario

    return verificar