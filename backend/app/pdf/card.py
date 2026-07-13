from reportlab.platypus import Table
from reportlab.platypus import TableStyle
from reportlab.platypus import Paragraph

from reportlab.lib import colors

from app.pdf.styles import (
    texto,
    GRID_COLOR,
    TABLE_PADDING,
)

COLOR_HEADER = colors.HexColor("#253A40")
COLOR_ROW = colors.HexColor("#F7F9FA")


def crear_card(titulo, datos):

    contenido = []

    # ==========================================================
    # TÍTULO
    # ==========================================================

    contenido.append([
        Paragraph(
            f"<font color='white'><b>{titulo.upper()}</b></font>",
            texto,
        )
    ])

    # ==========================================================
    # CAMPOS
    # ==========================================================

    for etiqueta, valor in datos:

        if valor is None:
            valor = ""

        contenido.append([
            Paragraph(
                f"<b>{etiqueta}</b><br/>{valor}",
                texto,
            )
        ])

    tabla = Table(
        contenido,
        colWidths=[500],
    )

    tabla.setStyle(TableStyle([

        # Borde
        ("BOX", (0, 0), (-1, -1), 0.7, GRID_COLOR),

        # Separadores internos
        ("INNERGRID", (0, 1), (-1, -1), 0.25, colors.HexColor("#E6E6E6")),

        # Cabecera
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_HEADER),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

        # Fondo
        ("BACKGROUND", (0, 1), (-1, -1), COLOR_ROW),

        # Padding
        ("TOPPADDING", (0, 0), (-1, -1), TABLE_PADDING),
        ("BOTTOMPADDING", (0, 0), (-1, -1), TABLE_PADDING),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),

        # Alineación
        ("VALIGN", (0, 0), (-1, -1), "TOP"),

    ]))

    return tabla