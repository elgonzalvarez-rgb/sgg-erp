from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from fastapi import status

from app.core.dependencies import get_plan_mantenimiento_service

from app.schemas.plan_mantenimiento import (
    PlanMantenimientoCreate,
    PlanMantenimientoRead,
    PlanMantenimientoUpdate,
)

from app.services.plan_mantenimiento_service import (
    PlanMantenimientoService,
)

router = APIRouter(
    prefix="/planes-mantenimiento",
    tags=["Planes de Mantenimiento"],
)


@router.get(
    "/",
    response_model=list[PlanMantenimientoRead],
)
def listar(
    service: PlanMantenimientoService = Depends(
        get_plan_mantenimiento_service
    ),
):
    return service.listar()


@router.get(
    "/vehiculo/{vehiculo_id}",
    response_model=list[PlanMantenimientoRead],
)
def listar_por_vehiculo(
    vehiculo_id: int,
    service: PlanMantenimientoService = Depends(
        get_plan_mantenimiento_service
    ),
):

    return service.obtener_por_vehiculo(
        vehiculo_id
    )


@router.post(
    "/",
    response_model=PlanMantenimientoRead,
    status_code=status.HTTP_201_CREATED,
)
def crear(
    datos: PlanMantenimientoCreate,
    service: PlanMantenimientoService = Depends(
        get_plan_mantenimiento_service
    ),
):

    modelo = service.crud.model(
        **datos.model_dump()
    )

    return service.create(modelo)


@router.put(
    "/{plan_id}",
    response_model=PlanMantenimientoRead,
)
def actualizar(
    plan_id: int,
    datos: PlanMantenimientoUpdate,
    service: PlanMantenimientoService = Depends(
        get_plan_mantenimiento_service
    ),
):

    plan = service.obtener(plan_id)

    if plan is None:

        raise HTTPException(
            status_code=404,
            detail="Plan no encontrado."
        )

    for campo, valor in datos.model_dump(
        exclude_unset=True
    ).items():

        setattr(
            plan,
            campo,
            valor,
        )

    service.update()

    return plan


@router.delete(
    "/{plan_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def eliminar(
    plan_id: int,
    service: PlanMantenimientoService = Depends(
        get_plan_mantenimiento_service
    ),
):

    plan = service.obtener(plan_id)

    if plan is None:

        raise HTTPException(
            status_code=404,
            detail="Plan no encontrado."
        )

    service.delete(plan)

    return None