from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.database import get_db

from app.schemas.recepcion_ot import (
    RecepcionOTCreate,
    RecepcionOTRead,
    RecepcionOTUpdate,
)

from app.services.recepcion_ot_service import RecepcionOTService

router = APIRouter(
    prefix="/recepciones",
    tags=["Recepción OT"],
)


@router.get("/", response_model=list[RecepcionOTRead])
def listar(
    db: Session = Depends(get_db),
):
    return RecepcionOTService(db).listar()


@router.get("/{recepcion_id}", response_model=RecepcionOTRead)
def obtener(
    recepcion_id: int,
    db: Session = Depends(get_db),
):
    service = RecepcionOTService(db)

    recepcion = service.obtener(recepcion_id)

    if recepcion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recepción no encontrada.",
        )

    return recepcion


@router.post(
    "/",
    response_model=RecepcionOTRead,
    status_code=status.HTTP_201_CREATED,
)
def crear(
    data: RecepcionOTCreate,
    db: Session = Depends(get_db),
):
    return RecepcionOTService(db).crear(data)


@router.put("/{recepcion_id}", response_model=RecepcionOTRead)
def actualizar(
    recepcion_id: int,
    data: RecepcionOTUpdate,
    db: Session = Depends(get_db),
):
    service = RecepcionOTService(db)

    try:
        return service.actualizar(
            recepcion_id,
            data,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.delete(
    "/{recepcion_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def eliminar(
    recepcion_id: int,
    db: Session = Depends(get_db),
):
    service = RecepcionOTService(db)

    try:
        service.eliminar(recepcion_id)
        return None

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )