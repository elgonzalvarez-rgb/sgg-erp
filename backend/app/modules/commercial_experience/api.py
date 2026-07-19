import csv
from datetime import date
from io import BytesIO, StringIO

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.database.database import get_db

from .schemas import (
    CommercialSummary,
    CustomerPortalSnapshot,
    NotificationPreviewRequest,
    NotificationPreviewResponse,
    ProfitabilityCostsUpdate,
    ProfitabilityOrderRead,
    ProfitabilitySummary,
    PortalAccessCreate,
    PortalAccessRead,
    PreventivePlanRead,
    PreventivePlanUpdate,
    PreventiveVisitComplete,
    SubscriptionRead,
    SubscriptionUpdate,
    PermanentPortalCreate,
    PermanentPortalRead,
    PortalQuoteDecision,
    CommunicationCreate,
)
from .service import CommercialExperienceService
from app.models.usuario import Usuario
from app.modules.security.dependencies import require_permissions
from app.core.security import crear_token, decodificar_token

router = APIRouter(
    prefix="/commercial-experience",
    tags=["Commercial Experience"],
)


@router.get("/summary", response_model=CommercialSummary)
def commercial_summary(db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("clients.view"))):
    return CommercialExperienceService(db).summary()


@router.get("/customers/{cliente_id}/portal", response_model=CustomerPortalSnapshot)
def customer_portal(cliente_id: int, db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("clients.view"))):
    result = CommercialExperienceService(db).customer_snapshot(cliente_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return result


@router.post("/notifications/preview", response_model=NotificationPreviewResponse)
def notification_preview(payload: NotificationPreviewRequest, db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("clients.view"))):
    result = CommercialExperienceService(db).notification_preview(
        cliente_id=payload.cliente_id,
        evento=payload.evento,
        referencia_id=payload.referencia_id,
        tipo=payload.tipo,
    )
    if result is None:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return result


@router.get("/profitability", response_model=ProfitabilitySummary)
def profitability(db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("finance.view"))):
    return CommercialExperienceService(db).profitability()


@router.put("/profitability/work-orders/{work_order_id}", response_model=ProfitabilityOrderRead)
def update_profitability(work_order_id: int, payload: ProfitabilityCostsUpdate, db: Session = Depends(get_db), user: Usuario = Depends(require_permissions("finance.manage"))):
    try:
        return CommercialExperienceService(db).update_profitability_costs(work_order_id, payload.costo_mano_obra_real, payload.otros_costos_reales, user.id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/portal/access", response_model=PortalAccessRead)
def create_portal_access(payload: PortalAccessCreate, db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("clients.view"))):
    customer = CommercialExperienceService(db).customer_snapshot(payload.cliente_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    token = crear_token(
        {"sub": f"portal:{payload.cliente_id}", "cliente_id": payload.cliente_id},
        expires_minutes=payload.vigencia_horas * 60,
        token_type="customer_portal",
    )
    return {"cliente_id": payload.cliente_id, "token": token, "vigencia_horas": payload.vigencia_horas, "path": f"/portal-cliente?token={token}"}


@router.get("/portal/public/{token}", response_model=CustomerPortalSnapshot)
def public_customer_portal(token: str, db: Session = Depends(get_db)):
    try:
        payload = decodificar_token(token)
        if payload.get("type") != "customer_portal" or not payload.get("cliente_id"):
            raise ValueError("Token de portal inválido")
        customer = CommercialExperienceService(db).customer_snapshot(int(payload["cliente_id"]))
    except (ValueError, TypeError):
        raise HTTPException(status_code=401, detail="El acceso al portal es inválido o expiró")
    if customer is None:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return customer


@router.get("/executive-report")
def executive_report(start: date | None = None, end: date | None = None, db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("reports.view"))):
    return CommercialExperienceService(db).executive_report(start, end)


@router.get("/executive-report/export.csv")
def executive_report_csv(start: date | None = None, end: date | None = None, db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("reports.view"))):
    report = CommercialExperienceService(db).executive_report(start, end)
    stream = StringIO()
    writer = csv.writer(stream, delimiter=";")
    writer.writerow(["Área", "Indicador", "Valor"])
    for area in ("operacion", "comercial", "finanzas", "preventivo"):
        for indicator, value in report[area].items():
            writer.writerow([area.title(), indicator.replace("_", " ").title(), value])
    content = "\ufeff" + stream.getvalue()
    return Response(content=content.encode("utf-8"), media_type="text/csv; charset=utf-8", headers={"Content-Disposition": "attachment; filename=SGG_reporte_ejecutivo.csv"})


@router.get("/executive-report/export.pdf")
def executive_report_pdf(start: date | None = None, end: date | None = None, db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("reports.view"))):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    report = CommercialExperienceService(db).executive_report(start, end)
    stream = BytesIO(); pdf = canvas.Canvas(stream, pagesize=A4); width, height = A4
    pdf.setTitle("SGG Reporte Ejecutivo"); pdf.setFont("Helvetica-Bold", 18); pdf.drawString(45, height - 55, "SGG · Reporte Ejecutivo")
    pdf.setFont("Helvetica", 9); pdf.drawString(45, height - 75, f"Periodo: {start or 'inicio'} a {end or 'hoy'}")
    y = height - 110
    for area in ("operacion", "comercial", "finanzas", "preventivo"):
        pdf.setFont("Helvetica-Bold", 13); pdf.drawString(45, y, area.title()); y -= 20
        pdf.setFont("Helvetica", 10)
        for indicator, value in report[area].items():
            pdf.drawString(60, y, indicator.replace("_", " ").title()); pdf.drawRightString(width - 45, y, str(value)); y -= 16
        y -= 10
    pdf.save(); return Response(content=stream.getvalue(), media_type="application/pdf", headers={"Content-Disposition": "attachment; filename=SGG_reporte_ejecutivo.pdf"})


@router.get("/maintenance/preventive", response_model=list[PreventivePlanRead])
def preventive_plans(db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("maintenance.view"))):
    return CommercialExperienceService(db).preventive_plans()


@router.put("/maintenance/preventive/{vehicle_id}", response_model=PreventivePlanRead)
def update_preventive_plan(vehicle_id: int, payload: PreventivePlanUpdate, db: Session = Depends(get_db), user: Usuario = Depends(require_permissions("maintenance.manage"))):
    try:
        return CommercialExperienceService(db).update_preventive_plan(vehicle_id, payload, user.nombre)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/maintenance/preventive/{vehicle_id}/complete", response_model=PreventivePlanRead)
def complete_preventive_visit(vehicle_id: int, payload: PreventiveVisitComplete, db: Session = Depends(get_db), user: Usuario = Depends(require_permissions("maintenance.manage"))):
    try:
        return CommercialExperienceService(db).complete_preventive_visit(vehicle_id, payload, user.nombre)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/subscription/plans")
def subscription_plans(_: Usuario = Depends(require_permissions("settings.manage"))):
    return CommercialExperienceService.PLAN_CATALOG


@router.get("/subscription", response_model=SubscriptionRead)
def subscription_status(db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("settings.manage"))):
    return CommercialExperienceService(db).subscription()


@router.put("/subscription", response_model=SubscriptionRead)
def subscription_update(payload: SubscriptionUpdate, db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("settings.manage"))):
    try:
        return CommercialExperienceService(db).update_subscription(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/portal/permanent", response_model=PermanentPortalRead)
def create_permanent_portal(payload: PermanentPortalCreate, db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("clients.view"))):
    try:
        return CommercialExperienceService(db).create_permanent_portal(payload.cliente_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/portal/permanent/{token}", response_model=CustomerPortalSnapshot)
def permanent_customer_portal(token: str, db: Session = Depends(get_db)):
    result = CommercialExperienceService(db).portal_customer_by_token(token)
    if not result:
        raise HTTPException(status_code=401, detail="Acceso inválido o revocado")
    return result


@router.post("/portal/permanent/{token}/quotes/{quote_id}/decision")
def permanent_quote_decision(token: str, quote_id: int, payload: PortalQuoteDecision, db: Session = Depends(get_db)):
    try:
        return CommercialExperienceService(db).portal_quote_decision(token, quote_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/communications/{cliente_id}")
def customer_communications(cliente_id: int, db: Session = Depends(get_db), _: Usuario = Depends(require_permissions("clients.view"))):
    return CommercialExperienceService(db).communications(cliente_id)


@router.post("/communications")
def record_customer_communication(payload: CommunicationCreate, db: Session = Depends(get_db), user: Usuario = Depends(require_permissions("clients.view"))):
    try:
        return CommercialExperienceService(db).record_communication(payload, user.id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
