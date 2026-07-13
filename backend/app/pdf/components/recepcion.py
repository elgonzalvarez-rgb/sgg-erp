from reportlab.platypus import Spacer

from app.pdf.card import crear_card


def limpiar(valor):

    if valor is None:
        return ""

    return str(valor)



def crear_recepcion(orden):

    datos = [

        (
            "Combustible",
            limpiar(
                getattr(
                    orden,
                    "nivel_combustible",
                    ""
                )
            ),
        ),


        (
            "Llaves",
            "Sí"
            if getattr(
                orden,
                "llaves",
                False
            )
            else "No",
        ),


        (
            "Documentación",
            "Sí"
            if getattr(
                orden,
                "documentacion",
                False
            )
            else "No",
        ),


        (
            "Observaciones",
            limpiar(
                getattr(
                    orden,
                    "observaciones_recepcion",
                    ""
                )
            ),
        ),

    ]


    story = []


    story.append(

        crear_card(

            "Recepción del Vehículo",

            datos

        )

    )


    story.append(
        Spacer(
            1,
            12
        )
    )


    return story