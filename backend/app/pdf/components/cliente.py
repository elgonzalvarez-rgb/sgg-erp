from reportlab.platypus import Spacer

from app.pdf.card import crear_card


def limpiar(valor):

    if valor is None:
        return ""

    return str(valor)


def crear_cliente(orden):

    cliente = getattr(
        orden,
        "cliente",
        None
    )

    if not cliente:

        return []


    datos = [

        (
            "Cliente",
            limpiar(
                getattr(
                    cliente,
                    "nombre",
                    ""
                )
            ),
        ),

        (
            "RUT",
            limpiar(
                getattr(
                    cliente,
                    "rut",
                    ""
                )
            ),
        ),

        (
            "Teléfono",
            limpiar(
                getattr(
                    cliente,
                    "telefono",
                    ""
                )
            ),
        ),

        (
            "Correo",
            limpiar(
                getattr(
                    cliente,
                    "email",
                    ""
                )
            ),
        ),

        (
            "Dirección",
            limpiar(
                getattr(
                    cliente,
                    "direccion",
                    ""
                )
            ),
        ),

    ]


    story = []


    story.append(

        crear_card(

            "Datos del Cliente",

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