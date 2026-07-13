from reportlab.platypus import Paragraph
from reportlab.platypus import Table
from reportlab.platypus import TableStyle
from reportlab.platypus import Spacer
from reportlab.lib import colors

from app.pdf.styles import (
    seccion,
    texto,
    HEADER_BACKGROUND,
    HEADER_TEXT,
    GRID_COLOR,
    ROW_ALT_BACKGROUND,
    TABLE_PADDING,
)


def crear_servicios(story, orden):

    story.append(
        Paragraph(
            "SERVICIOS REALIZADOS",
            seccion,
        )
    )

    encabezado = [[
        "Código",
        "Descripción",
        "Cant.",
        "Valor Unit.",
        "Total"
    ]]

    filas = []

    total = 0

    servicios = getattr(orden, "servicios", [])

    for servicio in servicios:

        codigo = getattr(servicio, "codigo", "") or ""

        descripcion = getattr(servicio, "descripcion", "") or ""

        cantidad = getattr(servicio, "cantidad", 1) or 1

        valor = float(
            getattr(servicio, "valor_unitario", 0) or 0
        )

        subtotal = cantidad * valor

        total += subtotal

        filas.append([

            codigo,

            descripcion,

            str(cantidad),

            f"$ {valor:,.0f}".replace(",", "."),

            f"$ {subtotal:,.0f}".replace(",", ".")

        ])

    if not filas:

        filas.append([

            "",

            "Sin servicios registrados",

            "",

            "",

            ""

        ])

    datos = encabezado + filas

    tabla = Table(
        datos,
        colWidths=[
            55,
            235,
            45,
            70,
            75,
        ]
    )

    estilo = [

        (
            "BACKGROUND",
            (0, 0),
            (-1, 0),
            HEADER_BACKGROUND,
        ),

        (
            "TEXTCOLOR",
            (0, 0),
            (-1, 0),
            HEADER_TEXT,
        ),

        (
            "FONTNAME",
            (0, 0),
            (-1, 0),
            "Helvetica-Bold",
        ),

        (
            "GRID",
            (0, 0),
            (-1, -1),
            0.4,
            GRID_COLOR,
        ),

        (
            "ALIGN",
            (2, 1),
            (-1, -1),
            "CENTER",
        ),

        (
            "VALIGN",
            (0, 0),
            (-1, -1),
            "MIDDLE",
        ),

        (
            "BOTTOMPADDING",
            (0, 0),
            (-1, -1),
            TABLE_PADDING,
        ),

        (
            "TOPPADDING",
            (0, 0),
            (-1, -1),
            TABLE_PADDING,
        )

    ]

    for i in range(1, len(datos)):

        if i % 2 == 0:

            estilo.append(

                (

                    "BACKGROUND",

                    (0, i),

                    (-1, i),

                    ROW_ALT_BACKGROUND,

                )

            )

    tabla.setStyle(TableStyle(estilo))

    story.append(tabla)

    story.append(Spacer(1, 12))