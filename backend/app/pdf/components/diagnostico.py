from reportlab.platypus import Paragraph
from reportlab.platypus import Table
from reportlab.platypus import TableStyle
from reportlab.platypus import Spacer

from reportlab.lib import colors

from app.pdf.styles import (
    texto,
    GRID_COLOR,
    TABLE_PADDING,
)


COLOR_HEADER = colors.HexColor("#253A40")
COLOR_BG = colors.HexColor("#F7F9FA")


def limpiar(valor):

    if valor is None:
        return ""

    return str(valor)



def crear_diagnostico(story, orden):


    titulo = Paragraph(
        "<b>DIAGNÓSTICO Y OBSERVACIONES</b>",
        texto,
    )


    story.append(titulo)

    story.append(
        Spacer(
            1,
            8
        )
    )


    observaciones_cliente = limpiar(
        getattr(
            orden,
            "observaciones_cliente",
            ""
        )
    )


    diagnostico = limpiar(
        getattr(
            orden,
            "diagnostico",
            ""
        )
    )


    recomendaciones = limpiar(
        getattr(
            orden,
            "recomendaciones",
            ""
        )
    )


    datos = [

        [
            Paragraph(
                "<b>Observaciones del Cliente</b>",
                texto,
            ),

            Paragraph(
                observaciones_cliente,
                texto,
            )

        ],


        [
            Paragraph(
                "<b>Diagnóstico Técnico</b>",
                texto,
            ),

            Paragraph(
                diagnostico,
                texto,
            )

        ],


        [
            Paragraph(
                "<b>Recomendaciones</b>",
                texto,
            ),

            Paragraph(
                recomendaciones,
                texto,
            )

        ],

    ]



    tabla = Table(
        datos,
        colWidths=[
            160,
            340,
        ],
    )



    tabla.setStyle(
        TableStyle([


            # borde exterior

            (
                "BOX",
                (0,0),
                (-1,-1),
                0.8,
                GRID_COLOR,
            ),


            # líneas internas

            (
                "INNERGRID",
                (0,0),
                (-1,-1),
                0.3,
                GRID_COLOR,
            ),


            # columna títulos

            (
                "BACKGROUND",
                (0,0),
                (0,-1),
                COLOR_BG,
            ),


            (
                "VALIGN",
                (0,0),
                (-1,-1),
                "TOP",
            ),


            (
                "LEFTPADDING",
                (0,0),
                (-1,-1),
                8,
            ),


            (
                "RIGHTPADDING",
                (0,0),
                (-1,-1),
                8,
            ),


            (
                "TOPPADDING",
                (0,0),
                (-1,-1),
                TABLE_PADDING,
            ),


            (
                "BOTTOMPADDING",
                (0,0),
                (-1,-1),
                TABLE_PADDING,
            ),


        ])
    )


    story.append(tabla)


    story.append(
        Spacer(
            1,
            12
        )
    )