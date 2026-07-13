from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.database import get_db

from app.schemas.historial_ot import (
    HistorialOTCreate,
    HistorialOTRead,
    HistorialOTUpdate,
)

from app.services.historial_ot_service import HistorialOTService

router = APIRouter(
    prefix="/historial",
    tags=["Historial OT"],
)


@router.get("/", response_model=list[HistorialOTRead])
def listar(
    db: Session = Depends(get_db),
):
    service = HistorialOTService(db)
    return service.listar()


@router.get("/{historial_id}", response_model=HistorialOTRead)
def obtener(
    historial_id: int,
    db: Session = Depends(get_db),
):
    service = HistorialOTService(db)

    historial = service.obtener(historial_id)

    if historial is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registro no encontrado.",
        )

    return historial


@router.post(
    "/",
    response_model=HistorialOTRead,
    status_code=status.HTTP_201_CREATED,
)
def crear(
    data: HistorialOTCreate,
    db: Session = Depends(get_db),
):
    service = HistorialOTService(db)
    return service.crear(data)


@router.put("/{historial_id}", response_model=HistorialOTRead)
def actualizar(
    historial_id: int,
    data: HistorialOTUpdate,
    db: Session = Depends(get_db),
):
    service = HistorialOTService(db)

    try:
        return service.actualizar(historial_id, data)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )


@router.delete(
    "/{historial_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def eliminar(
    historial_id: int,
    db: Session = Depends(get_db),
):
    service = HistorialOTService(db)

    try:
        service.eliminar(historial_id)
        return None

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )