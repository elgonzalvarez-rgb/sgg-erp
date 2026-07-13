from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status
from sqlalchemy.orm import Session

from app.database.database import get_db

from app.schemas.mano_obra_ot import (
    ManoObraOTCreate,
    ManoObraOTRead,
    ManoObraOTUpdate,
)

from app.services.mano_obra_ot_service import ManoObraOTService

router = APIRouter(
    prefix="/mano-obra",
    tags=["Mano de Obra OT"],
)


@router.get(
    "/",
    response_model=list[ManoObraOTRead],
)
def listar(
    db: Session = Depends(get_db),
):
    service = ManoObraOTService(db)
    return service.listar()


@router.get(
    "/{item_id}",
    response_model=ManoObraOTRead,
)
def obtener(
    item_id: int,
    db: Session = Depends(get_db),
):

    service = ManoObraOTService(db)

    item = service.obtener(item_id)

    if item is None:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registro no encontrado.",
        )

    return item


@router.post(
    "/",
    response_model=ManoObraOTRead,
    status_code=status.HTTP_201_CREATED,
)
def crear(
    datos: ManoObraOTCreate,
    db: Session = Depends(get_db),
):

    service = ManoObraOTService(db)

    return service.crear(datos)


@router.put(
    "/{item_id}",
    response_model=ManoObraOTRead,
)
def actualizar(
    item_id: int,
    datos: ManoObraOTUpdate,
    db: Session = Depends(get_db),
):

    service = ManoObraOTService(db)

    try:

        return service.actualizar(
            item_id,
            datos,
        )

    except ValueError as e:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def eliminar(
    item_id: int,
    db: Session = Depends(get_db),
):

    service = ManoObraOTService(db)

    try:

        service.eliminar(item_id)

        return None

    except ValueError as e:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )