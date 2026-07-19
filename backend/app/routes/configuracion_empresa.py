from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.configuracion_empresa import ConfiguracionEmpresa, Sucursal
from app.schemas.configuracion_empresa import (
    ConfiguracionEmpresaOut,
    ConfiguracionEmpresaUpdate,
    SucursalCreate,
    SucursalOut,
    SucursalUpdate,
)

router = APIRouter(prefix="/configuracion", tags=["Configuración"])


def _configuracion(db: Session) -> ConfiguracionEmpresa:
    registro = db.query(ConfiguracionEmpresa).order_by(ConfiguracionEmpresa.id.asc()).first()
    if registro is None:
        registro = ConfiguracionEmpresa()
        db.add(registro)
        db.commit()
        db.refresh(registro)
    return registro


@router.get("/empresa", response_model=ConfiguracionEmpresaOut)
def obtener_empresa(db: Session = Depends(get_db)):
    return _configuracion(db)


@router.put("/empresa", response_model=ConfiguracionEmpresaOut)
def actualizar_empresa(payload: ConfiguracionEmpresaUpdate, db: Session = Depends(get_db)):
    registro = _configuracion(db)
    for campo, valor in payload.model_dump().items():
        setattr(registro, campo, valor)
    db.commit()
    db.refresh(registro)
    return registro


@router.get("/sucursales", response_model=list[SucursalOut])
def listar_sucursales(db: Session = Depends(get_db)):
    return db.query(Sucursal).order_by(Sucursal.es_principal.desc(), Sucursal.nombre.asc()).all()


@router.post("/sucursales", response_model=SucursalOut, status_code=status.HTTP_201_CREATED)
def crear_sucursal(payload: SucursalCreate, db: Session = Depends(get_db)):
    existe = db.query(Sucursal).filter(Sucursal.codigo == payload.codigo.strip().upper()).first()
    if existe:
        raise HTTPException(status_code=409, detail="Ya existe una sucursal con ese código")
    data = payload.model_dump()
    data["codigo"] = data["codigo"].strip().upper()
    if data["es_principal"]:
        db.query(Sucursal).update({Sucursal.es_principal: False})
    registro = Sucursal(**data)
    db.add(registro)
    db.commit()
    db.refresh(registro)
    return registro


@router.put("/sucursales/{sucursal_id}", response_model=SucursalOut)
def actualizar_sucursal(sucursal_id: int, payload: SucursalUpdate, db: Session = Depends(get_db)):
    registro = db.get(Sucursal, sucursal_id)
    if registro is None:
        raise HTTPException(status_code=404, detail="Sucursal no encontrada")
    data = payload.model_dump()
    data["codigo"] = data["codigo"].strip().upper()
    duplicada = (
        db.query(Sucursal)
        .filter(Sucursal.codigo == data["codigo"], Sucursal.id != sucursal_id)
        .first()
    )
    if duplicada:
        raise HTTPException(status_code=409, detail="Ya existe una sucursal con ese código")
    if data["es_principal"]:
        db.query(Sucursal).filter(Sucursal.id != sucursal_id).update({Sucursal.es_principal: False})
    for campo, valor in data.items():
        setattr(registro, campo, valor)
    db.commit()
    db.refresh(registro)
    return registro
