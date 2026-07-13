from reportlab.platypus import Paragraph
from reportlab.platypus import Table
from reportlab.platypus import TableStyle
from reportlab.platypus import Spacer

from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT


from app.pdf.styles import (
    texto,
    total,
    HEADER_BACKGROUND,
    HEADER_TEXT,
    GRID_COLOR,
    TABLE_PADDING,
)


IVA = 0.19



COLOR_TOTAL = colors.HexColor("#0B5D1E")
COLOR_TOTAL_BG = colors.HexColor("#D9F2D9")
COLOR_BG = colors.HexColor("#F5F5F5")



def moneda(valor):

    return (
        "$ "
        + f"{valor:,.0f}"
        .replace(",", ".")
    )



def numero(valor):

    try:
        return float(valor or 0)

    except:

        return 0



def crear_totales(story, orden):


    total_servicios = sum(

        numero(
            getattr(
                s,
                "valor",
                0
            )
        )

        for s in getattr(
            orden,
            "servicios",
            []
        )

    )



    total_repuestos = sum(

        numero(
            getattr(
                r,
                "cantidad",
                1
            )
        )

        *
        numero(
            getattr(
                r,
                "valor_unitario",
                0
            )
        )

        for r in getattr(
            orden,
            "repuestos",
            []
        )

    )



    total_mano_obra = sum(

        numero(
            getattr(
                m,
                "horas",
                0
            )
        )

        *
        numero(
            getattr(
                m,
                "valor_hora",
                0
            )
        )

        for m in getattr(
            orden,
            "mano_obra",
            []
        )

    )



    subtotal = (

        total_servicios
        +
        total_repuestos
        +
        total_mano_obra

    )


    iva = subtotal * IVA


    total_general = subtotal + iva



    story.append(

        Paragraph(
            "<b>Resumen Económico</b>",
            texto
        )

    )


    story.append(
        Spacer(
            1,
            8
        )
    )



    datos = [


        [
            "Concepto",
            "Monto"
        ],


        [
            "Servicios",
            moneda(total_servicios)
        ],


        [
            "Mano de Obra",
            moneda(total_mano_obra)
        ],


        [
            "Repuestos",
            moneda(total_repuestos)
        ],


        [
            "Subtotal Neto",
            moneda(subtotal)
        ],


        [
            "IVA 19%",
            moneda(iva)
        ],


        [
            "TOTAL GENERAL",
            moneda(total_general)
        ],

    ]



    tabla = Table(

        datos,

        colWidths=[
            260,
            140
        ],

        hAlign="RIGHT"

    )



    tabla.setStyle(

        TableStyle([


            (
                "BACKGROUND",
                (0,0),
                (-1,0),
                HEADER_BACKGROUND
            ),


            (
                "TEXTCOLOR",
                (0,0),
                (-1,0),
                HEADER_TEXT
            ),


            (
                "FONTNAME",
                (0,0),
                (-1,0),
                "Helvetica-Bold"
            ),


            (
                "GRID",
                (0,0),
                (-1,-1),
                0.4,
                GRID_COLOR
            ),


            (
                "ALIGN",
                (1,1),
                (-1,-1),
                "RIGHT"
            ),


            (
                "BACKGROUND",
                (0,4),
                (-1,5),
                COLOR_BG
            ),


            (
                "FONTNAME",
                (0,4),
                (-1,5),
                "Helvetica-Bold"
            ),



            (
                "BACKGROUND",
                (0,6),
                (-1,6),
                COLOR_TOTAL_BG
            ),


            (
                "TEXTCOLOR",
                (0,6),
                (-1,6),
                COLOR_TOTAL
            ),


            (
                "FONTNAME",
                (0,6),
                (-1,6),
                "Helvetica-Bold"
            ),


            (
                "FONTSIZE",
                (0,6),
                (-1,6),
                12
            ),


            (
                "TOPPADDING",
                (0,0),
                (-1,-1),
                TABLE_PADDING
            ),


            (
                "BOTTOMPADDING",
                (0,0),
                (-1,-1),
                TABLE_PADDING
            ),


        ])

    )


    story.append(tabla)



    story.append(
        Spacer(
            1,
            15
        )
    )



    total.alignment = TA_RIGHT



    story.append(

        Paragraph(

            f"<b>TOTAL A PAGAR&nbsp;&nbsp; {moneda(total_general)}</b>",

            total

        )

    )


    story.append(
        Spacer(
            1,
            20
        )
    )