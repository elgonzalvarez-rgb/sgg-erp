from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.inventory_integration.schemas import InventoryAvailability, OperationResult, ReservationCreate, ReservationRead, ShortageRequestCreate, ShortageRequestRead
from app.modules.inventory_integration.service import InventoryIntegrationService
from app.modules.security.dependencies import require_permissions

router = APIRouter(prefix="/inventory-integration", tags=["Inventario + OT 7.6"])

@router.get("/parts/{part_id}/availability", response_model=InventoryAvailability)
def availability(part_id: int, db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("work_orders.view"))):
    return InventoryIntegrationService(db).availability(part_id)

@router.get("/work-orders/{order_id}/reservations", response_model=list[ReservationRead])
def reservations(order_id: int, db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("work_orders.view"))):
    return InventoryIntegrationService(db).list_order(order_id)

@router.post("/work-orders/{order_id}/reservations", response_model=OperationResult)
def reserve(order_id: int, data: ReservationCreate, db: Session = Depends(get_db), user: Usuario = Depends(require_permissions("work_orders.update"))):
    reservation, availability = InventoryIntegrationService(db).reserve(order_id, data.spare_part_id, data.quantity, user.id)
    return {"message": "Stock reservado correctamente", "reservation": reservation, "availability": availability}

@router.post("/reservations/{reservation_id}/release", response_model=OperationResult)
def release(reservation_id: int, db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("work_orders.update"))):
    reservation, availability = InventoryIntegrationService(db).release(reservation_id)
    return {"message": "Reserva liberada", "reservation": reservation, "availability": availability}

@router.post("/reservations/{reservation_id}/consume", response_model=OperationResult)
def consume(reservation_id: int, db: Session = Depends(get_db), user: Usuario = Depends(require_permissions("work_orders.update"))):
    reservation, availability = InventoryIntegrationService(db).consume(reservation_id, user.id)
    return {"message": "Reserva consumida y stock descontado", "reservation": reservation, "availability": availability}

@router.post("/work-orders/{order_id}/shortage-request", response_model=ShortageRequestRead)
def request_shortage(order_id: int, data: ShortageRequestCreate, db: Session = Depends(get_db), user: Usuario = Depends(require_permissions("inventory.update"))):
    return InventoryIntegrationService(db).request_shortage(order_id, data.spare_part_id, data.quantity, data.priority, data.notes, user.id)
