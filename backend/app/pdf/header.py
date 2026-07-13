from datetime import datetime

from reportlab.lib.colors import HexColor

from app.pdf.helpers import (
    obtener_logo,
    obtener_qr_ot,
)

COLOR_PRINCIPAL = HexColor("#253A40")


def crear_header(canvas, doc, orden):

    canvas.saveState()

    width, height = doc.pagesize

    # ==========================================================
    # LOGO
    # ==========================================================

    logo = obtener_logo()

    if logo:
        canvas.drawImage(
            logo,
            40,
            height - 92,
            width=65,
            height=65,
            preserveAspectRatio=True,
            mask="auto",
        )

    # ==========================================================
    # DATOS EMPRESA
    # ==========================================================

    canvas.setFillColor(COLOR_PRINCIPAL)

    canvas.setFont("Helvetica-Bold", 18)
    canvas.drawString(
        115,
        height - 40,
        "SGG"
    )

    canvas.setFont("Helvetica", 10)
    canvas.drawString(
        115,
        height - 56,
        "Confianza que mueve tu negocio"
    )

    canvas.setFont("Helvetica", 8)

    canvas.drawString(
        115,
        height - 71,
        "www.mantenimientosgg.cl"
    )

    canvas.drawString(
        115,
        height - 83,
        "contacto@mantenimientosgg.cl"
    )

    canvas.drawString(
        115,
        height - 95,
        "+56 9 4917 1835"
    )

    # ==========================================================
    # QR DINÁMICO
    # ==========================================================

    qr = obtener_qr_ot(orden)

    canvas.drawImage(
        qr,
        width - 95,
        height - 92,
        width=55,
        height=55,
        preserveAspectRatio=True,
        mask="auto",
    )

    # ==========================================================
    # TÍTULO
    # ==========================================================

    canvas.setFont("Helvetica-Bold", 16)

    canvas.drawRightString(
        width - 110,
        height - 40,
        "ORDEN DE TRABAJO",
    )

    # ==========================================================
    # OT
    # ==========================================================

    canvas.setFont("Helvetica-Bold", 12)

    numero = getattr(orden, "numero_ot", orden.id)

    canvas.drawRightString(
        width - 110,
        height - 58,
        f"OT {numero}",
    )

    # ==========================================================
    # FECHA
    # ==========================================================

    canvas.setFont("Helvetica", 9)

    canvas.drawRightString(
        width - 110,
        height - 74,
        datetime.now().strftime("%d/%m/%Y %H:%M"),
    )

    # ==========================================================
    # ESTADO
    # ==========================================================

    estado = getattr(orden, "estado", "ABIERTA")

    canvas.setFont("Helvetica-Bold", 9)

    canvas.drawRightString(
        width - 110,
        height - 89,
        estado,
    )

    # ==========================================================
    # LÍNEA
    # ==========================================================

    canvas.setStrokeColor(COLOR_PRINCIPAL)

    canvas.setLineWidth(1)

    canvas.line(
        40,
        height - 110,
        width - 40,
        height - 110,
    )

    canvas.restoreState()