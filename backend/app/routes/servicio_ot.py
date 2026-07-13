from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status

from app.core.dependencies import get_servicio_ot_service

from app.schemas.servicio_ot import (
    ServicioOTCreate,
    ServicioOTRead,
    ServicioOTUpdate,
)

from app.services.servicio_ot_service import ServicioOTService

router = APIRouter(
    prefix="/servicios-ot",
    tags=["Servicios OT"],
)


@router.get(
    "/",
    response_model=list[ServicioOTRead],
)
def listar(
    service: ServicioOTService = Depends(get_servicio_ot_service),
):
    return service.listar()


@router.get(
    "/{item_id}",
    response_model=ServicioOTRead,
)
def obtener(
    item_id: int,
    service: ServicioOTService = Depends(get_servicio_ot_service),
):

    item = service.obtener(item_id)

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registro no encontrado.",
        )

    return item


@router.post(
    "/",
    response_model=ServicioOTRead,
    status_code=status.HTTP_201_CREATED,
)
def crear(
    datos: ServicioOTCreate,
    service: ServicioOTService = Depends(get_servicio_ot_service),
):

    return service.crear(datos)


@router.put(
    "/{item_id}",
    response_model=ServicioOTRead,
)
def actualizar(
    item_id: int,
    datos: ServicioOTUpdate,
    service: ServicioOTService = Depends(get_servicio_ot_service),
):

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
    service: ServicioOTService = Depends(get_servicio_ot_service),
):

    try:
        service.eliminar(item_id)
        return None

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )