from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.orden_trabajo import OrdenTrabajo
from app.models.repuesto import Repuesto
from app.models.usuario import Usuario
from app.modules.purchasing.models import PurchaseOrder, PurchaseOrderItem, Supplier
from app.modules.security.dependencies import require_permissions

router = APIRouter(
    prefix="/integrated-operations",
    tags=["Release 8 · Operación integral"],
)

CLOSED_STATES = {
    "terminada", "terminado", "completada", "completado",
    "entregada", "entregado", "cerrada", "cerrado", "anulada", "anulado",
}
IN_PROGRESS_STATES = {
    "en proceso", "en reparación", "en reparacion", "ejecución", "ejecucion",
    "control calidad", "control de calidad",
}
WAITING_PARTS_TOKENS = ("repuesto", "stock", "compra")
OPEN_PURCHASE_STATES = {"BORRADOR", "EMITIDA", "ENVIADA", "PARCIAL", "PENDIENTE"}


def _normalized(value: str | None) -> str:
    return (value or "").strip().lower()


def _is_open(order: OrdenTrabajo) -> bool:
    return _normalized(order.estado) not in CLOSED_STATES


@router.get("/summary")
def get_integrated_summary(
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("work_orders.view")),
):
    orders = list(db.scalars(select(OrdenTrabajo)))
    parts = list(db.scalars(select(Repuesto).where(Repuesto.activo.is_(True))))
    purchase_orders = list(db.scalars(select(PurchaseOrder)))

    open_orders = [order for order in orders if _is_open(order)]
    low_stock = [
        part for part in parts
        if float(part.stock or 0) <= float(part.stock_minimo or 0)
    ]
    out_of_stock = [part for part in parts if float(part.stock or 0) <= 0]
    open_purchases = [
        po for po in purchase_orders
        if (po.estado or "").strip().upper() in OPEN_PURCHASE_STATES
    ]

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "work_orders": {
            "open": len(open_orders),
            "in_progress": sum(
                _normalized(order.estado) in IN_PROGRESS_STATES for order in orders
            ),
            "waiting_parts": sum(
                any(token in _normalized(order.estado) for token in WAITING_PARTS_TOKENS)
                for order in open_orders
            ),
            "unassigned": sum(order.mecanico_id is None for order in open_orders),
            "open_value": round(sum(float(order.total or 0) for order in open_orders), 2),
        },
        "inventory": {
            "active_parts": len(parts),
            "low_stock": len(low_stock),
            "out_of_stock": len(out_of_stock),
            "inventory_cost": round(
                sum(float(part.stock or 0) * float(part.costo or 0) for part in parts),
                2,
            ),
        },
        "purchasing": {
            "open_orders": len(open_purchases),
            "open_value": round(sum(float(po.total or 0) for po in open_purchases), 2),
            "active_suppliers": int(
                db.scalar(select(func.count(Supplier.id)).where(Supplier.activo.is_(True))) or 0
            ),
        },
    }


@router.get("/work-orders")
def get_work_orders(
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("work_orders.view")),
):
    limit = min(max(limit, 1), 250)
    rows = db.scalars(
        select(OrdenTrabajo)
        .order_by(OrdenTrabajo.fecha_ingreso.desc())
        .limit(limit)
    )
    return [
        {
            "id": row.id,
            "number": row.numero_ot,
            "status": row.estado,
            "priority": row.prioridad,
            "mechanic_id": row.mecanico_id,
            "entry_date": row.fecha_ingreso.isoformat() if row.fecha_ingreso else None,
            "total": round(float(row.total or 0), 2),
        }
        for row in rows
    ]


@router.get("/inventory/alerts")
def get_inventory_alerts(
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("inventory.view")),
):
    limit = min(max(limit, 1), 250)
    parts = list(
        db.scalars(
            select(Repuesto)
            .where(
                Repuesto.activo.is_(True),
                Repuesto.stock <= Repuesto.stock_minimo,
            )
            .order_by(Repuesto.stock.asc(), Repuesto.nombre.asc())
            .limit(limit)
        )
    )
    return [
        {
            "id": part.id,
            "code": part.codigo,
            "name": part.nombre,
            "stock": float(part.stock or 0),
            "minimum_stock": float(part.stock_minimo or 0),
            "suggested_purchase": max(
                float(part.stock_maximo or part.stock_minimo or 0) - float(part.stock or 0),
                0,
            ),
            "supplier": part.proveedor,
            "location": part.ubicacion,
        }
        for part in parts
    ]


@router.get("/purchasing/open")
def get_open_purchases(
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("inventory.view")),
):
    limit = min(max(limit, 1), 250)
    orders = list(
        db.scalars(
            select(PurchaseOrder)
            .where(PurchaseOrder.estado.in_(OPEN_PURCHASE_STATES))
            .order_by(PurchaseOrder.fecha_emision.desc())
            .limit(limit)
        )
    )
    return [
        {
            "id": order.id,
            "number": order.numero,
            "status": order.estado,
            "supplier_id": order.proveedor_id,
            "supplier": order.proveedor.razon_social if order.proveedor else None,
            "issued_at": order.fecha_emision.isoformat() if order.fecha_emision else None,
            "expected_at": (
                order.fecha_entrega_estimada.isoformat()
                if order.fecha_entrega_estimada else None
            ),
            "total": round(float(order.total or 0), 2),
            "pending_items": sum(
                max(float(item.cantidad or 0) - float(item.cantidad_recibida or 0), 0)
                for item in order.items
            ),
        }
        for order in orders
    ]
