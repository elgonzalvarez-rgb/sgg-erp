from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.security.dependencies import require_permissions
from app.modules.work_orders.constants import WorkOrderPriority, WorkOrderStatus
from app.modules.work_orders.schemas import (
    DiscountUpdate,
    LaborCreate,
    MechanicListItem,
    PartCreate,
    WorkOrderAssignMechanic,
    WorkOrderChangeStatus,
    WorkOrderDiagnosisUpdate,
    WorkOrderListItem,
    WorkOrderRead,
    WorkOrderTransitionRead,
    ExecutionComment,
    ExecutionSummaryRead,
    TechnicalLogCreate,
    TechnicalClosureRead,
    TechnicalClosureUpdate,
    TechnicalClosureReview,
    TechnicalClosureReopen,
    FinancialClosureRead,
    FinancialClosureUpdate,
    FinancialClosureReview,
)
from app.modules.work_orders.service import WorkOrderService


router = APIRouter(
    prefix="/work-orders",
    tags=["Órdenes de Trabajo 5.3.2"],
)


@router.get("/", response_model=list[WorkOrderListItem])
def list_work_orders(
    q: str | None = Query(default=None, max_length=120),
    work_order_status: WorkOrderStatus | None = Query(
        default=None,
        alias="status",
    ),
    priority: WorkOrderPriority | None = Query(default=None),
    mechanic_id: int | None = Query(default=None, gt=0),
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permissions("work_orders.view")),
):
    return WorkOrderService(db, current_user).list(
        query=q,
        status=work_order_status.value if work_order_status else None,
        priority=priority.value if priority else None,
        mechanic_id=mechanic_id,
        limit=limit,
        offset=offset,
    )


@router.get("/mechanics", response_model=list[MechanicListItem])
def list_mechanics(
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permissions("work_orders.view")),
):
    return WorkOrderService(db).list_mechanics()


@router.get(
    "/{work_order_id}/transitions",
    response_model=WorkOrderTransitionRead,
)
def get_work_order_transitions(
    work_order_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permissions("work_orders.view")),
):
    return WorkOrderService(db, current_user).transitions(work_order_id)


@router.get("/{work_order_id}", response_model=WorkOrderRead)
def get_work_order(
    work_order_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permissions("work_orders.view")),
):
    return WorkOrderService(db, current_user).get(work_order_id)


@router.post("/{work_order_id}/claim", response_model=WorkOrderRead)
def claim_work_order(
    work_order_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permissions("work_orders.update")),
):
    return WorkOrderService(db, current_user).claim(work_order_id)


@router.patch("/{work_order_id}/mechanic", response_model=WorkOrderRead)
def assign_mechanic(
    work_order_id: int,
    data: WorkOrderAssignMechanic,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("work_orders.update")
    ),
):
    return WorkOrderService(db).assign_mechanic(
        work_order_id,
        data,
        current_user,
    )


@router.patch("/{work_order_id}/status", response_model=WorkOrderRead)
def change_status(
    work_order_id: int,
    data: WorkOrderChangeStatus,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("work_orders.update")
    ),
):
    return WorkOrderService(db).change_status(
        work_order_id,
        data,
        current_user,
    )


@router.patch("/{work_order_id}/diagnosis", response_model=WorkOrderRead)
def update_diagnosis(
    work_order_id: int,
    data: WorkOrderDiagnosisUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("work_orders.update")
    ),
):
    return WorkOrderService(db).update_diagnosis(
        work_order_id,
        data,
        current_user,
    )


@router.post(
    "/{work_order_id}/labor",
    response_model=WorkOrderRead,
    status_code=status.HTTP_201_CREATED,
)
def add_labor(
    work_order_id: int,
    data: LaborCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("work_orders.update")
    ),
):
    return WorkOrderService(db).add_labor(
        work_order_id,
        data,
        current_user,
    )


@router.delete(
    "/{work_order_id}/labor/{item_id}",
    response_model=WorkOrderRead,
)
def delete_labor(
    work_order_id: int,
    item_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("work_orders.update")
    ),
):
    return WorkOrderService(db).delete_labor(
        work_order_id,
        item_id,
        current_user,
    )


@router.post(
    "/{work_order_id}/parts",
    response_model=WorkOrderRead,
    status_code=status.HTTP_201_CREATED,
)
def add_part(
    work_order_id: int,
    data: PartCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("work_orders.update")
    ),
):
    return WorkOrderService(db).add_part(
        work_order_id,
        data,
        current_user,
    )


@router.delete(
    "/{work_order_id}/parts/{item_id}",
    response_model=WorkOrderRead,
)
def delete_part(
    work_order_id: int,
    item_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("work_orders.update")
    ),
):
    return WorkOrderService(db).delete_part(
        work_order_id,
        item_id,
        current_user,
    )


@router.patch("/{work_order_id}/discount", response_model=WorkOrderRead)
def update_discount(
    work_order_id: int,
    data: DiscountUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions("work_orders.update")
    ),
):
    return WorkOrderService(db).update_discount(
        work_order_id,
        data,
        current_user,
    )


@router.get(
    "/{work_order_id}/execution",
    response_model=ExecutionSummaryRead,
)
def get_execution_summary(
    work_order_id: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permissions("work_orders.view")),
):
    service = WorkOrderService(db, current_user)
    service.get(work_order_id)
    return service.execution_summary(work_order_id)


@router.post(
    "/{work_order_id}/execution/start",
    response_model=ExecutionSummaryRead,
)
def start_execution(
    work_order_id: int,
    data: ExecutionComment,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permissions("work_orders.update")),
):
    return WorkOrderService(db).start_execution(work_order_id, data, current_user)


@router.post(
    "/{work_order_id}/execution/pause",
    response_model=ExecutionSummaryRead,
)
def pause_execution(
    work_order_id: int,
    data: ExecutionComment,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permissions("work_orders.update")),
):
    return WorkOrderService(db).pause_execution(work_order_id, data, current_user)


@router.post(
    "/{work_order_id}/execution/resume",
    response_model=ExecutionSummaryRead,
)
def resume_execution(
    work_order_id: int,
    data: ExecutionComment,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permissions("work_orders.update")),
):
    return WorkOrderService(db).resume_execution(work_order_id, data, current_user)


@router.post(
    "/{work_order_id}/execution/finish",
    response_model=ExecutionSummaryRead,
)
def finish_execution(
    work_order_id: int,
    data: ExecutionComment,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permissions("work_orders.update")),
):
    return WorkOrderService(db).finish_execution(work_order_id, data, current_user)


@router.post(
    "/{work_order_id}/technical-log",
    response_model=WorkOrderRead,
    status_code=status.HTTP_201_CREATED,
)
def add_technical_log(
    work_order_id: int,
    data: TechnicalLogCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permissions("work_orders.update")),
):
    return WorkOrderService(db).add_technical_log(work_order_id, data, current_user)


@router.get("/{work_order_id}/technical-closure", response_model=TechnicalClosureRead)
def get_technical_closure(work_order_id: int, db: Session = Depends(get_db), current_user: Usuario = Depends(require_permissions("work_orders.view"))):
    return WorkOrderService(db, current_user).technical_closure(work_order_id)


@router.put("/{work_order_id}/technical-closure", response_model=TechnicalClosureRead)
def save_technical_closure(work_order_id: int, data: TechnicalClosureUpdate, db: Session = Depends(get_db), current_user: Usuario = Depends(require_permissions("work_orders.update"))):
    return WorkOrderService(db).save_technical_closure(work_order_id, data, current_user)


@router.post("/{work_order_id}/technical-closure/submit", response_model=TechnicalClosureRead)
def submit_technical_closure(work_order_id: int, db: Session = Depends(get_db), current_user: Usuario = Depends(require_permissions("work_orders.update"))):
    return WorkOrderService(db).submit_technical_closure(work_order_id, current_user)


@router.post("/{work_order_id}/technical-closure/approve", response_model=TechnicalClosureRead)
def approve_technical_closure(work_order_id: int, data: TechnicalClosureReview, db: Session = Depends(get_db), current_user: Usuario = Depends(require_permissions("work_orders.update"))):
    return WorkOrderService(db).review_technical_closure(work_order_id, current_user, True, data.comentario)


@router.post("/{work_order_id}/technical-closure/return", response_model=TechnicalClosureRead)
def return_technical_closure(work_order_id: int, data: TechnicalClosureReview, db: Session = Depends(get_db), current_user: Usuario = Depends(require_permissions("work_orders.update"))):
    return WorkOrderService(db).review_technical_closure(work_order_id, current_user, False, data.comentario)


@router.post("/{work_order_id}/technical-closure/reopen", response_model=TechnicalClosureRead)
def reopen_technical_closure(work_order_id: int, data: TechnicalClosureReopen, db: Session = Depends(get_db), current_user: Usuario = Depends(require_permissions("work_orders.update"))):
    return WorkOrderService(db).reopen_technical_closure(work_order_id, current_user, data.motivo)


@router.get("/{work_order_id}/technical-closure/pdf")
def technical_closure_pdf(work_order_id: int, db: Session = Depends(get_db), current_user: Usuario = Depends(require_permissions("work_orders.view"))):
    from app.pdf.cierre_tecnico_pdf import build_technical_closure_pdf
    service = WorkOrderService(db, current_user)
    order = service.get(work_order_id)
    closure = service.technical_closure(work_order_id)
    content = build_technical_closure_pdf(order, closure)
    return Response(content=content, media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="{order.numero_ot}_informe_tecnico.pdf"'})


@router.get("/{work_order_id}/financial-closure", response_model=FinancialClosureRead)
def get_financial_closure(work_order_id: int, db: Session = Depends(get_db), current_user: Usuario = Depends(require_permissions("work_orders.view"))):
    return WorkOrderService(db, current_user).financial_closure(work_order_id)


@router.put("/{work_order_id}/financial-closure", response_model=FinancialClosureRead)
def save_financial_closure(work_order_id: int, data: FinancialClosureUpdate, db: Session = Depends(get_db), current_user: Usuario = Depends(require_permissions("work_orders.update"))):
    return WorkOrderService(db).save_financial_closure(work_order_id, data, current_user)


@router.post("/{work_order_id}/financial-closure/close", response_model=FinancialClosureRead)
def close_financial_closure(work_order_id: int, db: Session = Depends(get_db), current_user: Usuario = Depends(require_permissions("work_orders.update"))):
    return WorkOrderService(db).close_financial(work_order_id, current_user)


@router.post("/{work_order_id}/financial-closure/reopen", response_model=FinancialClosureRead)
def reopen_financial_closure(work_order_id: int, data: FinancialClosureReview, db: Session = Depends(get_db), current_user: Usuario = Depends(require_permissions("work_orders.update"))):
    return WorkOrderService(db).reopen_financial(work_order_id, current_user, data.motivo)
