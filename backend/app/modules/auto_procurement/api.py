from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.auto_procurement.schemas import AutomaticRequisitionRequest, AutomaticRequisitionResponse, ShortageAnalysisRequest, ShortageAnalysisResponse
from app.modules.auto_procurement.service import AutoProcurementService
from app.modules.security.dependencies import require_permissions
router=APIRouter(prefix="/auto-procurement",tags=["Abastecimiento automático 7.6.1"])
@router.post("/work-orders/{work_order_id}/shortages/analyze",response_model=ShortageAnalysisResponse)
def analyze_shortages(work_order_id:int,data:ShortageAnalysisRequest,db:Session=Depends(get_db),_:Usuario=Depends(require_permissions("work_orders.view"))):
    items=AutoProcurementService(db).analyze(work_order_id,data.items)
    return {"work_order_id":work_order_id,"has_shortages":any(i["shortage_quantity"]>0 for i in items),"items":items}
@router.post("/work-orders/{work_order_id}/purchase-requisition",response_model=AutomaticRequisitionResponse,status_code=status.HTTP_201_CREATED)
def create_purchase_requisition(work_order_id:int,data:AutomaticRequisitionRequest,db:Session=Depends(get_db),current_user:Usuario=Depends(require_permissions("inventory.update"))):
    return AutoProcurementService(db).create_requisition(work_order_id,data,current_user)
