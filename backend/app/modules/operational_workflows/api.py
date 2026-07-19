from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.usuario import Usuario
from app.modules.operational_workflows.schemas import (
    ReceptionOperationalFlowCreate,
    ReceptionOperationalFlowRead,
)
from app.modules.operational_workflows.service import (
    ReceptionOperationalWorkflowService,
)
from app.modules.security.dependencies import require_permissions


router = APIRouter(
    prefix="/operational-workflows",
    tags=["Integración Operativa"],
)


@router.post(
    "/receptions/{reception_id}/schedule",
    response_model=ReceptionOperationalFlowRead,
    status_code=status.HTTP_201_CREATED,
)
def reception_to_work_order_and_schedule(
    reception_id: int,
    data: ReceptionOperationalFlowCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(
        require_permissions(
            "receptions.manage",
            "work_orders.create",
        )
    ),
):
    return ReceptionOperationalWorkflowService(db).execute(
        reception_id,
        data,
        current_user,
    )
