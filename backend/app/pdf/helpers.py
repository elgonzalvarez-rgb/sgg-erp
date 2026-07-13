from pathlib import Path
from io import BytesIO

import qrcode

from reportlab.lib.utils import ImageReader


# ==========================================================
# DATOS EMPRESA SGG
# ==========================================================

EMPRESA = "Servicio Gestión GG"

SLOGAN = "Confianza que mueve tu negocio"

WEB = "www.mantenimientosgg.cl"

EMAIL = "contacto@mantenimientosgg.cl"

TELEFONO = "+56 9 4917 1835"


# ==========================================================
# RUTAS
# ==========================================================

BASE_DIR = Path(__file__).resolve().parents[1]

ASSETS_DIR = BASE_DIR / "assets"

LOGO_PATH = ASSETS_DIR / "logo.png"


# ==========================================================
# LOGO
# ==========================================================


def cargar_logo():

    if LOGO_PATH.exists():

        return str(LOGO_PATH)

    return None



# mantener compatibilidad
def obtener_logo():

    return cargar_logo()



# ==========================================================
# QR DINÁMICO OT
# ==========================================================


URL_BASE = "https://www.mantenimientosgg.cl/ot"



def obtener_qr_ot(orden):


    numero = getattr(
        orden,
        "numero_ot",
        None
    )


    if not numero:

        numero = getattr(
            orden,
            "id",
            "0"
        )


    url = f"{URL_BASE}/{numero}"


    qr = qrcode.QRCode(

        version=2,

        error_correction=qrcode.constants.ERROR_CORRECT_M,

        box_size=8,

        border=1,

    )


    qr.add_data(url)

    qr.make(
        fit=True
    )


    imagen = qr.make_image(

        fill_color="black",

        back_color="white",

    )


    buffer = BytesIO()


    imagen.save(
        buffer,
        format="PNG"
    )


    buffer.seek(0)


    return ImageReader(buffer)