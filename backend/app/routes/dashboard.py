from fastapi import APIRouter, Depends

from app.core.dependencies import get_dashboard_service
from app.schemas.dashboard import DashboardKPIs
from app.services.dashboard_service import DashboardService

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


@router.get(
    "/kpis",
    response_model=DashboardKPIs,
)
def obtener_dashboard(
    service: DashboardService = Depends(get_dashboard_service),
):
    return service.obtener_kpis()