from reportlab.platypus import Spacer

from app.pdf.card import crear_card


def limpiar(valor):

    if valor is None:
        return ""

    return str(valor)


def crear_vehiculo(orden):

    vehiculo = getattr(
        orden,
        "vehiculo",
        None
    )

    if not vehiculo:

        return []


    datos = [

        (
            "Marca",
            limpiar(
                getattr(
                    vehiculo,
                    "marca",
                    ""
                )
            ),
        ),

        (
            "Modelo",
            limpiar(
                getattr(
                    vehiculo,
                    "modelo",
                    ""
                )
            ),
        ),

        (
            "Patente",
            limpiar(
                getattr(
                    vehiculo,
                    "patente",
                    ""
                )
            ),
        ),

        (
            "Año",
            limpiar(
                getattr(
                    vehiculo,
                    "anio",
                    ""
                )
            ),
        ),

        (
            "Kilometraje",
            limpiar(
                getattr(
                    vehiculo,
                    "kilometraje",
                    ""
                )
            ),
        ),

    ]


    story = []


    story.append(

        crear_card(

            "Datos del Vehículo",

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