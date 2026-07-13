from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db

from app.schemas.orden_trabajo import (
    OrdenTrabajoCreate,
    OrdenTrabajoRead,
    OrdenTrabajoUpdate,
)

from app.services.orden_trabajo_service import (
    OrdenTrabajoService,
)

router = APIRouter(
    prefix="/ordenes-trabajo",
    tags=["Órdenes de Trabajo"],
)


@router.get("/", response_model=list[OrdenTrabajoRead])
def listar(db: Session = Depends(get_db)):
    return OrdenTrabajoService(db).listar()


@router.get("/{orden_id}", response_model=OrdenTrabajoRead)
def obtener(
    orden_id: int,
    db: Session = Depends(get_db),
):
    return OrdenTrabajoService(db).obtener(orden_id)


@router.post("/", response_model=OrdenTrabajoRead)
def crear(
    datos: OrdenTrabajoCreate,
    db: Session = Depends(get_db),
):
    return OrdenTrabajoService(db).crear(datos)


@router.put("/{orden_id}", response_model=OrdenTrabajoRead)
def actualizar(
    orden_id: int,
    datos: OrdenTrabajoUpdate,
    db: Session = Depends(get_db),
):
    return OrdenTrabajoService(db).actualizar(
        orden_id,
        datos,
    )


@router.post("/{orden_id}/cerrar")
def cerrar_ot(
    orden_id: int,
    db: Session = Depends(get_db),
):
    return OrdenTrabajoService(db).cerrar_ot(
        orden_id
    )


@router.delete("/{orden_id}")
def eliminar(
    orden_id: int,
    db: Session = Depends(get_db),
):
    return OrdenTrabajoService(db).eliminar(
        orden_id
    )