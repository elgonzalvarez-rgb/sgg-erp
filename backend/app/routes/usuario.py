from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.database import get_db

from app.schemas.usuario import (
    UsuarioCreate,
    UsuarioRead,
    UsuarioUpdate,
)

from app.services.usuario_service import UsuarioService

router = APIRouter(
    prefix="/usuarios",
    tags=["Usuarios"],
)


@router.get("/", response_model=list[UsuarioRead])
def listar(
    db: Session = Depends(get_db),
):
    service = UsuarioService(db)
    return service.listar()


@router.get("/{usuario_id}", response_model=UsuarioRead)
def obtener(
    usuario_id: int,
    db: Session = Depends(get_db),
):
    service = UsuarioService(db)

    usuario = service.obtener(usuario_id)

    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado.",
        )

    return usuario


@router.post(
    "/",
    response_model=UsuarioRead,
    status_code=status.HTTP_201_CREATED,
)
def crear(
    data: UsuarioCreate,
    db: Session = Depends(get_db),
):
    service = UsuarioService(db)

    usuario = service.crear(
        service.crud.model(**data.model_dump())
    )

    return usuario


@router.put(
    "/{usuario_id}",
    response_model=UsuarioRead,
)
def actualizar(
    usuario_id: int,
    data: UsuarioUpdate,
    db: Session = Depends(get_db),
):
    service = UsuarioService(db)

    usuario = service.obtener(usuario_id)

    if usuario is None:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado.",
        )

    for campo, valor in data.model_dump(exclude_unset=True).items():
        setattr(usuario, campo, valor)

    service.update()

    return usuario


@router.delete(
    "/{usuario_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def eliminar(
    usuario_id: int,
    db: Session = Depends(get_db),
):
    service = UsuarioService(db)

    usuario = service.obtener(usuario_id)

    if usuario is None:
        raise HTTPException(
            status_code=404,
            detail="Usuario no encontrado.",
        )

    service.delete(usuario)

    return None