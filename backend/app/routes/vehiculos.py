from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db

from app.schemas.vehiculo import (
    VehiculoCreate,
    VehiculoRead,
    VehiculoUpdate,
)

from app.services.vehiculo_service import VehiculoService

router = APIRouter(
    prefix="/vehiculos",
    tags=["Vehículos"],
)


@router.get("/", response_model=list[VehiculoRead])
def listar(db: Session = Depends(get_db)):
    return VehiculoService(db).listar()


@router.post("/", response_model=VehiculoRead)
def crear(
    datos: VehiculoCreate,
    db: Session = Depends(get_db),
):
    return VehiculoService(db).crear(datos)


@router.get("/patente/{patente}")
def buscar_patente(
    patente: str,
    db: Session = Depends(get_db),
):
    return VehiculoService(db).obtener_por_patente(
        patente
    )


@router.get("/cliente/{cliente_id}")
def buscar_cliente(
    cliente_id: int,
    db: Session = Depends(get_db),
):
    return VehiculoService(db).obtener_por_cliente(
        cliente_id
    )


@router.get("/{vehiculo_id}", response_model=VehiculoRead)
def obtener(
    vehiculo_id: int,
    db: Session = Depends(get_db),
):
    return VehiculoService(db).obtener(vehiculo_id)


@router.put("/{vehiculo_id}", response_model=VehiculoRead)
def actualizar(
    vehiculo_id: int,
    datos: VehiculoUpdate,
    db: Session = Depends(get_db),
):
    return VehiculoService(db).actualizar(
        vehiculo_id,
        datos,
    )


@router.delete("/{vehiculo_id}")
def eliminar(
    vehiculo_id: int,
    db: Session = Depends(get_db),
):
    return VehiculoService(db).eliminar(
        vehiculo_id,
    )
