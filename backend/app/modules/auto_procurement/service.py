from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.core.exceptions import NotFoundException
from app.models.orden_trabajo import OrdenTrabajo
from app.models.repuesto import Repuesto
from app.modules.inventory_integration.models import InventoryReservation
from app.modules.purchasing.models import Supplier, SupplierPart
from app.modules.purchasing.schemas import PurchaseRequisitionCreate, PurchaseRequisitionItemCreate
from app.modules.purchasing.service import PurchaseRequisitionService

class AutoProcurementService:
    def __init__(self, db: Session): self.db = db
    def _order(self, work_order_id: int):
        order=self.db.get(OrdenTrabajo, work_order_id)
        if order is None: raise NotFoundException("Orden de trabajo", work_order_id)
        return order
    def _reserved(self, spare_part_id: int) -> float:
        value=self.db.scalar(select(func.coalesce(func.sum(InventoryReservation.quantity),0)).where(InventoryReservation.spare_part_id==spare_part_id, InventoryReservation.status=="RESERVED"))
        return float(value or 0)
    def _supplier(self, spare_part_id: int):
        stmt=(select(SupplierPart,Supplier).join(Supplier,Supplier.id==SupplierPart.proveedor_id).where(SupplierPart.repuesto_id==spare_part_id,Supplier.activo.is_(True)).order_by(SupplierPart.es_preferido.desc(),SupplierPart.plazo_entrega_dias.asc(),SupplierPart.precio_ultimo.asc()).limit(1))
        return self.db.execute(stmt).first()
    def analyze(self, work_order_id: int, items):
        self._order(work_order_id); result=[]
        for requested in items:
            part=self.db.get(Repuesto, requested.spare_part_id)
            if part is None: raise NotFoundException("Repuesto", requested.spare_part_id)
            stock=float(part.stock or 0); reserved=self._reserved(part.id); available=max(stock-reserved,0); required=float(requested.required_quantity); shortage=max(required-available,0)
            row=self._supplier(part.id); supplier_part=row[0] if row else None; supplier=row[1] if row else None
            result.append({"spare_part_id":part.id,"code":getattr(part,"codigo",None),"description":getattr(part,"nombre",None) or getattr(part,"descripcion",None) or f"Repuesto {part.id}","required_quantity":required,"physical_stock":stock,"reserved_stock":reserved,"available_stock":available,"shortage_quantity":shortage,"suggested_supplier_id":supplier.id if supplier else None,"suggested_supplier_name":((supplier.nombre_fantasia or supplier.razon_social) if supplier else None),"expected_lead_time_days":(int(supplier_part.plazo_entrega_dias or supplier.plazo_entrega_dias or 0) if supplier_part and supplier else None),"last_price":(float(supplier_part.precio_ultimo or 0) if supplier_part else None)})
        return result
    def create_requisition(self, work_order_id: int, data, current_user):
        order=self._order(work_order_id); shortages=self.analyze(work_order_id,data.items); missing=[i for i in shortages if i["shortage_quantity"]>0]
        if not missing: return {"created":False,"message":"La orden de trabajo no presenta faltantes de inventario.","work_order_id":work_order_id,"shortages":shortages}
        payload=PurchaseRequisitionCreate(prioridad=data.priority,centro_costo=data.cost_center or f"OT-{work_order_id}",motivo=f"Abastecimiento automático para OT {work_order_id}",observaciones=data.notes or f"Generada automáticamente por faltantes detectados en la OT {work_order_id}.",items=[PurchaseRequisitionItemCreate(repuesto_id=i["spare_part_id"],descripcion=i["description"],cantidad=i["shortage_quantity"],observaciones=f"OT {work_order_id}; disponible {i['available_stock']:g}; requerido {i['required_quantity']:g}.",urgencia=data.priority) for i in missing])
        service=PurchaseRequisitionService(self.db); req=service.create(payload,current_user)
        if data.submit_immediately: req=service.submit(req.id,current_user)
        return {"created":True,"message":"Solicitud de compra generada desde los faltantes de la OT.","work_order_id":order.id,"requisition_id":req.id,"requisition_number":req.numero,"requisition_status":req.estado,"shortages":shortages}
