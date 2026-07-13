from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.database import get_db

from app.schemas.repuesto_ot import (
    RepuestoOTCreate,
    RepuestoOTRead,
    RepuestoOTUpdate,
)

from app.services.repuesto_ot_service import RepuestoOTService

router = APIRouter(
    prefix="/repuestos-ot",
    tags=["Repuestos OT"],
)


@router.get("/", response_model=list[RepuestoOTRead])
def listar(
    db: Session = Depends(get_db),
):
    service = RepuestoOTService(db)
    return service.listar()


@router.get("/{item_id}", response_model=RepuestoOTRead)
def obtener(
    item_id: int,
    db: Session = Depends(get_db),
):
    service = RepuestoOTService(db)

    item = service.obtener(item_id)

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registro no encontrado.",
        )

    return item


@router.post(
    "/",
    response_model=RepuestoOTRead,
    status_code=status.HTTP_201_CREATED,
)
def crear(
    datos: RepuestoOTCreate,
    db: Session = Depends(get_db),
):
    service = RepuestoOTService(db)
    return service.crear(datos)


@router.put("/{item_id}", response_model=RepuestoOTRead)
def actualizar(
    item_id: int,
    datos: RepuestoOTUpdate,
    db: Session = Depends(get_db),
):
    service = RepuestoOTService(db)

    try:
        return service.actualizar(item_id, datos)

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
    service = RepuestoOTService(db)

    try:
        service.eliminar(item_id)
        return None

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )