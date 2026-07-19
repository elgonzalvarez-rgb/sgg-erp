from reportlab.platypus import Paragraph
from reportlab.platypus import Table
from reportlab.platypus import TableStyle
from reportlab.platypus import Spacer
from reportlab.lib import colors

from app.pdf.styles import (
    seccion,
    HEADER_BACKGROUND,
    HEADER_TEXT,
    GRID_COLOR,
    TABLE_PADDING,
)


def crear_mano_obra(story, orden):

    story.append(
        Paragraph(
            "MANO DE OBRA",
            seccion,
        )
    )

    if getattr(orden, "modalidad_operacion", "") == "MANTENIMIENTO_ACTIVO_PROPIO":
        datos = [["Técnico", "Trabajo realizado", "Horas"]]
        for item in getattr(orden, "mano_obra", []):
            mecanico = item.mecanico.nombre if getattr(item, "mecanico", None) else ""
            datos.append([mecanico, item.descripcion or "", f"{item.horas or 0:.2f}"])
        if len(datos) == 1:
            datos.append(["", "Sin trabajos registrados", ""])
        tabla = Table(datos, colWidths=[110, 285, 65])
        tabla.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), HEADER_BACKGROUND),
            ("TEXTCOLOR", (0, 0), (-1, 0), HEADER_TEXT),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.35, GRID_COLOR),
            ("BOTTOMPADDING", (0, 0), (-1, -1), TABLE_PADDING),
            ("TOPPADDING", (0, 0), (-1, -1), TABLE_PADDING),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        story.append(tabla)
        story.append(Spacer(1, 12))
        return

    encabezado = [
        "Mecánico",
        "Trabajo",
        "Horas",
        "Valor Hora",
        "Subtotal",
    ]

    datos = [encabezado]

    total = 0

    for item in getattr(orden, "mano_obra", []):

        horas = item.horas or 0
        valor = item.valor_hora or 0
        subtotal = horas * valor

        total += subtotal

        mecanico = ""

        if getattr(item, "mecanico", None):
            mecanico = item.mecanico.nombre

        datos.append(
            [
                mecanico,
                item.descripcion or "",
                f"{horas:.2f}",
                f"${valor:,.0f}",
                f"${subtotal:,.0f}",
            ]
        )

    datos.append(
        [
            "",
            "",
            "",
            "TOTAL",
            f"${total:,.0f}",
        ]
    )

    tabla = Table(
        datos,
        colWidths=[
            90,
            190,
            45,
            70,
            85,
        ],
    )

    estilo = TableStyle([

        ("BACKGROUND", (0,0), (-1,0), HEADER_BACKGROUND),
        ("TEXTCOLOR", (0,0), (-1,0), HEADER_TEXT),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),

        ("GRID", (0,0), (-1,-1), 0.35, GRID_COLOR),

        ("BOTTOMPADDING", (0,0), (-1,-1), TABLE_PADDING),
        ("TOPPADDING", (0,0), (-1,-1), TABLE_PADDING),

        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),

        ("ALIGN", (2,1), (-1,-1), "RIGHT"),

        ("FONTNAME", (0,-1), (-1,-1), "Helvetica-Bold"),
        ("BACKGROUND", (3,-1), (-1,-1), colors.HexColor("#EEEEEE")),
    ])

    for fila in range(1, len(datos)-1):

        if fila % 2 == 0:

            estilo.add(
                "BACKGROUND",
                (0,fila),
                (-1,fila),
                colors.HexColor("#FAFAFA"),
            )

    tabla.setStyle(estilo)

    story.append(tabla)

    story.append(Spacer(1, 12))
