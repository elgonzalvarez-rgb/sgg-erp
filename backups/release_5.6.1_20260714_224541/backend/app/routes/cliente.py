from fastapi import APIRouter

router = APIRouter(
    prefix="/clientes",
    tags=["Clientes"],
)


@router.get("/")
def listar_clientes():

    return [

        {
            "id": 1,
            "nombre": "Transportes GG",
            "rut": "76.123.456-7",
            "telefono": "+56911111111",
            "correo": "contacto@gg.cl",
            "direccion": "Santiago"
        },

        {
            "id": 2,
            "nombre": "Minera Norte",
            "rut": "76.987.654-3",
            "telefono": "+56922222222",
            "correo": "info@mineranorte.cl",
            "direccion": "Antofagasta"
        },

        {
            "id": 3,
            "nombre": "Logística Sur",
            "rut": "77.555.444-8",
            "telefono": "+56933333333",
            "correo": "contacto@logisticasur.cl",
            "direccion": "Puerto Montt"
        }

    ]