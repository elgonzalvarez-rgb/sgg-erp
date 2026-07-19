from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors


LABELS = {
    "area_limpia": "Área limpia y ordenada",
    "protecciones": "Protecciones reinstaladas",
    "prueba_funcional": "Prueba funcional realizada",
    "sin_fugas": "Sin fugas ni anomalías visibles",
    "herramientas_retiradas": "Herramientas y residuos retirados",
}


def build_technical_closure_pdf(order, closure: dict) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
    styles = getSampleStyleSheet()
    story = [Paragraph("SGG ERP · Informe técnico definitivo", styles["Title"]), Spacer(1, 8)]
    story.append(Table([
        ["OT", order.numero_ot, "Estado", order.estado],
        ["Cliente", order.cliente.nombre, "Activo", f"{order.vehiculo.patente} · {order.vehiculo.marca} {order.vehiculo.modelo}"],
        ["Técnico", order.mecanico.nombre if order.mecanico else "Sin asignar", "Resultado", closure.get("resultado") or "—"],
    ], colWidths=[24*mm, 58*mm, 24*mm, 66*mm], style=TableStyle([
        ("GRID", (0,0), (-1,-1), .5, colors.grey), ("BACKGROUND", (0,0), (0,-1), colors.HexColor("#e8eef5")),
        ("BACKGROUND", (2,0), (2,-1), colors.HexColor("#e8eef5")), ("VALIGN", (0,0), (-1,-1), "TOP"),
    ])))
    story += [Spacer(1, 12), Paragraph("Trabajo realizado", styles["Heading2"]), Paragraph(closure.get("trabajo_realizado") or "—", styles["BodyText"])]
    story += [Spacer(1, 8), Paragraph("Checklist final", styles["Heading2"])]
    checks = closure.get("checklist") or {}
    for code, label in LABELS.items():
        story.append(Paragraph(("☑" if checks.get(code) else "☐") + " " + label, styles["BodyText"]))
    for title, key in [("Recomendaciones", "recomendaciones"), ("Pendientes", "pendientes"), ("Recibido por", "recibido_por"), ("Revisión del Supervisor", "comentario_supervisor")]:
        story += [Spacer(1, 8), Paragraph(title, styles["Heading3"]), Paragraph(closure.get(key) or "—", styles["BodyText"])]
    story += [Spacer(1, 12), Paragraph(f"Fotografías finales registradas: {closure.get('fotos_finales', 0)}", styles["BodyText"]), Paragraph(f"Estado del cierre: {closure.get('estado', 'BORRADOR')}", styles["BodyText"])]
    doc.build(story)
    return buffer.getvalue()
