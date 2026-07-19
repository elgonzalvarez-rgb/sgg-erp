from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.security.dependencies import require_permissions
from app.schemas.repuesto import InventarioResumen, MovimientoCreate, MovimientoRead, RepuestoCreate, RepuestoRead, RepuestoUpdate
from app.services.repuesto_service import RepuestoService

router = APIRouter(prefix="/repuestos", tags=["Inventario Inteligente 5.6"] )

@router.get("/", response_model=list[RepuestoRead])
def listar(query: str | None = None, solo_criticos: bool = False, db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("work_orders.view"))):
    return RepuestoService(db).listar(query=query, solo_criticos=solo_criticos)

@router.get("/resumen", response_model=InventarioResumen)
def resumen(db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("work_orders.view"))):
    return RepuestoService(db).resumen()

@router.get("/stock/bajo", response_model=list[RepuestoRead])
def stock_bajo(db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("work_orders.view"))):
    return RepuestoService(db).listar(solo_criticos=True)

@router.get("/{repuesto_id}/kardex", response_model=list[MovimientoRead])
def kardex(repuesto_id: int, limit: int = Query(default=100, ge=1, le=500), db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("work_orders.view"))):
    return RepuestoService(db).kardex(repuesto_id, limit)

@router.post("/{repuesto_id}/movimientos", response_model=RepuestoRead)
def movimiento(repuesto_id: int, data: MovimientoCreate, db: Session = Depends(get_db), current_user: Usuario = Depends(require_permissions("work_orders.update"))):
    return RepuestoService(db).mover(repuesto_id, data, current_user)

@router.get("/{repuesto_id}", response_model=RepuestoRead)
def obtener(repuesto_id: int, db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("work_orders.view"))):
    return RepuestoService(db).obtener(repuesto_id)

@router.post("/", response_model=RepuestoRead, status_code=status.HTTP_201_CREATED)
def crear(data: RepuestoCreate, db: Session = Depends(get_db), current_user: Usuario = Depends(require_permissions("work_orders.update"))):
    return RepuestoService(db).crear(data, current_user)

@router.put("/{repuesto_id}", response_model=RepuestoRead)
def actualizar(repuesto_id: int, data: RepuestoUpdate, db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("work_orders.update"))):
    return RepuestoService(db).actualizar(repuesto_id, data)

@router.delete("/{repuesto_id}")
def eliminar(repuesto_id: int, db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("work_orders.update"))):
    return RepuestoService(db).eliminar(repuesto_id)
