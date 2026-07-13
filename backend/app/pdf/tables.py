from reportlab.platypus import Table
from reportlab.platypus import TableStyle

from reportlab.lib import colors


def estilo_tabla(tabla):

    tabla.setStyle(

        TableStyle(

            [

                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0B4F71")),

                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),

                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),

                ("TOPPADDING", (0, 0), (-1, -1), 6),

                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

            ]

        )

    )

    return tabla