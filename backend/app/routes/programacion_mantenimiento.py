from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status

from app.core.dependencies import get_programacion_mantenimiento_service

from app.schemas.programacion_mantenimiento import (
    ProgramacionMantenimientoCreate,
    ProgramacionMantenimientoRead,
    ProgramacionMantenimientoUpdate,
)

from app.services.programacion_mantenimiento_service import (
    ProgramacionMantenimientoService,
)

router = APIRouter(
    prefix="/programacion-mantenimiento",
    tags=["Programación Mantenimiento"],
)


@router.get(
    "/",
    response_model=list[ProgramacionMantenimientoRead],
)
def listar(
    service: ProgramacionMantenimientoService = Depends(
        get_programacion_mantenimiento_service
    ),
):
    return service.listar()


@router.get(
    "/{item_id}",
    response_model=ProgramacionMantenimientoRead,
)
def obtener(
    item_id: int,
    service: ProgramacionMantenimientoService = Depends(
        get_programacion_mantenimiento_service
    ),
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
    response_model=ProgramacionMantenimientoRead,
)
def crear(
    datos: ProgramacionMantenimientoCreate,
    service: ProgramacionMantenimientoService = Depends(
        get_programacion_mantenimiento_service
    ),
):
    return service.crear(datos)


@router.put(
    "/{item_id}",
    response_model=ProgramacionMantenimientoRead,
)
def actualizar(
    item_id: int,
    datos: ProgramacionMantenimientoUpdate,
    service: ProgramacionMantenimientoService = Depends(
        get_programacion_mantenimiento_service
    ),
):
    return service.actualizar(item_id, datos)


@router.delete(
    "/{item_id}",
    status_code=204,
)
def eliminar(
    item_id: int,
    service: ProgramacionMantenimientoService = Depends(
        get_programacion_mantenimiento_service
    ),
):
    service.eliminar(item_id)
    return None