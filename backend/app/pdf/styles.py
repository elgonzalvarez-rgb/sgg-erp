from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm

# ==========================================================
# CONFIGURACIÓN GENERAL
# ==========================================================

styles = getSampleStyleSheet()

# ==========================================================
# COLORES CORPORATIVOS
# ==========================================================

COLOR_PRIMARIO = colors.HexColor("#253A40")
COLOR_SECUNDARIO = colors.HexColor("#8BC53F")
COLOR_TURQUESA = colors.HexColor("#3DB4B2")

COLOR_GRIS = colors.HexColor("#ECEFF1")
COLOR_BORDE = colors.HexColor("#CFD8DC")

COLOR_TEXTO = colors.HexColor("#263238")
COLOR_BLANCO = colors.white

# ==========================================================
# MÁRGENES
# ==========================================================

MARGEN_X = 18 * mm
MARGEN_Y = 18 * mm

ANCHO_UTIL = 174 * mm

# ==========================================================
# FUENTES
# ==========================================================

FUENTE = "Helvetica"
FUENTE_BOLD = "Helvetica-Bold"

# ==========================================================
# TÍTULO PRINCIPAL
# ==========================================================

titulo = styles["Heading1"]

titulo.fontName = FUENTE_BOLD
titulo.fontSize = 22
titulo.leading = 24
titulo.textColor = COLOR_PRIMARIO
titulo.alignment = TA_CENTER

# ==========================================================
# SUBTÍTULO
# ==========================================================

subtitulo = styles["Heading2"]

subtitulo.fontName = FUENTE_BOLD
subtitulo.fontSize = 13
subtitulo.leading = 16
subtitulo.textColor = COLOR_SECUNDARIO
subtitulo.alignment = TA_LEFT

# ==========================================================
# ESTILO SECCIÓN (COMPATIBILIDAD PDF PREMIUM)
# ==========================================================

seccion = styles["Heading2"]

seccion.fontName = FUENTE_BOLD
seccion.fontSize = 11
seccion.leading = 14
seccion.textColor = COLOR_PRIMARIO
seccion.spaceBefore = 0
seccion.spaceAfter = 6
seccion.alignment = TA_LEFT

# ==========================================================
# TEXTO NORMAL
# ==========================================================

texto = styles["BodyText"]

texto.fontName = FUENTE
texto.fontSize = 9
texto.leading = 13
texto.textColor = COLOR_TEXTO
texto.alignment = TA_LEFT

# ==========================================================
# TEXTO PEQUEÑO
# ==========================================================

texto_small = styles["BodyText"]

texto_small.fontName = FUENTE
texto_small.fontSize = 8
texto_small.leading = 10
texto_small.textColor = COLOR_TEXTO

# ==========================================================
# PIE DE PÁGINA
# ==========================================================

footer = styles["BodyText"]

footer.fontName = FUENTE
footer.fontSize = 8
footer.leading = 10
footer.textColor = colors.grey
footer.alignment = TA_CENTER

# ==========================================================
# TOTAL
# ==========================================================

total = styles["Heading2"]

total.fontName = FUENTE_BOLD
total.fontSize = 16
total.leading = 18
total.textColor = COLOR_PRIMARIO
total.alignment = TA_RIGHT

# ==========================================================
# TABLAS
# ==========================================================

HEADER_BACKGROUND = COLOR_PRIMARIO
HEADER_TEXT = COLOR_BLANCO

ROW_BACKGROUND = colors.white
ROW_ALT_BACKGROUND = COLOR_GRIS

GRID_COLOR = COLOR_BORDE

TABLE_PADDING = 6

# ==========================================================
# ESPACIADOS
# ==========================================================

ESPACIADO_SECCION = 8 * mm
ESPACIADO_TABLA = 4 * mm
ESPACIADO_FINAL = 10 * mm