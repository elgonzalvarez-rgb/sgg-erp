from reportlab.platypus import Table
from reportlab.platypus import TableStyle
from reportlab.platypus import Spacer
from reportlab.platypus import Paragraph

from reportlab.lib import colors


from app.pdf.styles import (
    texto,
    GRID_COLOR,
    TABLE_PADDING,
)



COLOR_HEADER = colors.HexColor("#253A40")
COLOR_BG = colors.HexColor("#F5F7F8")



def crear_firmas(story):


    story.append(
        Spacer(
            1,
            20
        )
    )


    story.append(

        Paragraph(
            "<b>FIRMAS Y RECEPCIÓN DEL SERVICIO</b>",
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

            Paragraph(
                "<b>CLIENTE</b>",
                texto
            ),


            Paragraph(
                "<b>SERVICIO TÉCNICO SGG</b>",
                texto
            ),

        ],



        [

            "",

            "",

        ],



        [

            "____________________________",

            "____________________________",

        ],



        [

            Paragraph(
                "Nombre:<br/>____________________",
                texto
            ),


            Paragraph(
                "Nombre:<br/>____________________",
                texto
            ),

        ],



        [

            Paragraph(
                "RUT:<br/>____________________",
                texto
            ),


            Paragraph(
                "Cargo:<br/>____________________",
                texto
            ),

        ],



        [

            Paragraph(
                "Fecha:<br/>____ / ____ / ______",
                texto
            ),


            Paragraph(
                "Fecha:<br/>____ / ____ / ______",
                texto
            ),

        ],


    ]



    tabla = Table(

        datos,

        colWidths=[
            250,
            250
        ],

        rowHeights=[

            22,
            35,
            25,
            30,
            30,
            30,

        ]

    )



    tabla.setStyle(

        TableStyle([


            # borde general

            (
                "BOX",
                (0,0),
                (-1,-1),
                0.8,
                GRID_COLOR
            ),


            # divisiones

            (
                "INNERGRID",
                (0,0),
                (-1,-1),
                0.4,
                GRID_COLOR
            ),


            (
                "BACKGROUND",
                (0,0),
                (-1,0),
                COLOR_HEADER
            ),


            (
                "TEXTCOLOR",
                (0,0),
                (-1,0),
                colors.white
            ),


            (
                "ALIGN",
                (0,0),
                (-1,-1),
                "CENTER"
            ),


            (
                "VALIGN",
                (0,0),
                (-1,-1),
                "MIDDLE"
            ),


            (
                "BACKGROUND",
                (0,1),
                (-1,-1),
                COLOR_BG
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
            20
        )

    )