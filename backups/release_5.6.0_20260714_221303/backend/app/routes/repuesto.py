from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db

from app.schemas.repuesto import (
    RepuestoCreate,
    RepuestoRead,
    RepuestoUpdate,
)

from app.services.repuesto_service import RepuestoService

router = APIRouter(
    prefix="/repuestos",
    tags=["Inventario"],
)


@router.get("/", response_model=list[RepuestoRead])
def listar(db: Session = Depends(get_db)):
    return RepuestoService(db).listar()


@router.get("/{id}", response_model=RepuestoRead)
def obtener(id: int, db: Session = Depends(get_db)):
    return RepuestoService(db).obtener(id)


@router.post("/", response_model=RepuestoRead)
def crear(data: RepuestoCreate, db: Session = Depends(get_db)):
    return RepuestoService(db).crear(data)


@router.put("/{id}", response_model=RepuestoRead)
def actualizar(id: int, data: RepuestoUpdate, db: Session = Depends(get_db)):
    return RepuestoService(db).actualizar(id, data)


@router.delete("/{id}")
def eliminar(id: int, db: Session = Depends(get_db)):
    return RepuestoService(db).eliminar(id)


@router.get("/codigo/{codigo}")
def codigo(codigo: str, db: Session = Depends(get_db)):
    return RepuestoService(db).buscar_codigo(codigo)


@router.get("/nombre/{nombre}")
def nombre(nombre: str, db: Session = Depends(get_db)):
    return RepuestoService(db).buscar_nombre(nombre)


@router.get("/stock/bajo")
def stock_bajo(db: Session = Depends(get_db)):
    return RepuestoService(db).obtener_stock_bajo()