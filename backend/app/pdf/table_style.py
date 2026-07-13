from reportlab.platypus import TableStyle
from reportlab.lib import colors

from app.pdf.styles import (
    HEADER_BACKGROUND,
    HEADER_TEXT,
    ROW_BACKGROUND,
    GRID_COLOR,
    TABLE_PADDING,
)


def estilo_tabla():

    return TableStyle([

        ("BACKGROUND", (0, 0), (-1, 0), HEADER_BACKGROUND),

        ("TEXTCOLOR", (0, 0), (-1, 0), HEADER_TEXT),

        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

        ("FONTSIZE", (0, 0), (-1, -1), 9),

        ("BOTTOMPADDING", (0, 0), (-1, 0), TABLE_PADDING),

        ("TOPPADDING", (0, 0), (-1, 0), TABLE_PADDING),

        ("BACKGROUND", (0, 1), (-1, -1), ROW_BACKGROUND),

        ("GRID", (0, 0), (-1, -1), 0.35, GRID_COLOR),

        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

    ])