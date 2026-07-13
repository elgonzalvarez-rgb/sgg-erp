from reportlab.lib.colors import HexColor

from app.pdf.helpers import (
    EMPRESA,
    WEB,
    EMAIL,
    TELEFONO,
)

COLOR_PRINCIPAL = HexColor("#253A40")
COLOR_GRIS = HexColor("#777777")


def crear_footer(canvas, doc):

    canvas.saveState()

    width, height = doc.pagesize

    # ==========================================================
    # LINEA SUPERIOR
    # ==========================================================

    canvas.setStrokeColor(COLOR_PRINCIPAL)
    canvas.setLineWidth(0.8)

    canvas.line(
        40,
        48,
        width - 40,
        48,
    )

    # ==========================================================
    # EMPRESA
    # ==========================================================

    canvas.setFillColor(COLOR_GRIS)

    canvas.setFont(
        "Helvetica-Bold",
        8,
    )

    canvas.drawString(
        40,
        34,
        EMPRESA,
    )

    # ==========================================================
    # CONTACTO
    # ==========================================================

    canvas.setFont(
        "Helvetica",
        7,
    )

    canvas.drawString(
        40,
        22,
        f"{WEB}   |   {EMAIL}   |   {TELEFONO}",
    )

    # ==========================================================
    # PAGINACION
    # ==========================================================

    canvas.setFont(
        "Helvetica",
        8,
    )

    canvas.drawRightString(
        width - 40,
        34,
        f"Página {canvas.getPageNumber()}",
    )

    # ==========================================================
    # COPYRIGHT
    # ==========================================================

    canvas.setFont(
        "Helvetica",
        6,
    )

    canvas.drawRightString(
        width - 40,
        22,
        "Sistema de Gestión de Taller SGG",
    )

    canvas.restoreState()