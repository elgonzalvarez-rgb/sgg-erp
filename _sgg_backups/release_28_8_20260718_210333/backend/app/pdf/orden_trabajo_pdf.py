from reportlab.platypus import SimpleDocTemplate


from app.pdf.styles import MARGEN_X


from app.pdf.header import crear_header


from app.pdf.components.footer import crear_footer


from app.pdf.helpers import obtener_qr_ot



from app.pdf.components.cliente import crear_cliente
from app.pdf.components.vehiculo import crear_vehiculo
from app.pdf.components.diagnostico import crear_diagnostico
from app.pdf.components.recepcion import crear_recepcion
from app.pdf.components.mano_obra import crear_mano_obra
from app.pdf.components.servicios import crear_servicios
from app.pdf.components.repuestos import crear_repuestos
from app.pdf.components.totales import crear_totales
from app.pdf.components.firmas import crear_firmas



def generar_pdf_ot(
        orden,
        ruta_pdf
):


    doc = SimpleDocTemplate(

        ruta_pdf,

        leftMargin=MARGEN_X,
        rightMargin=MARGEN_X,

        topMargin=110,
        bottomMargin=80,

    )


    story = []
    es_interna = getattr(orden, "modalidad_operacion", "") == "MANTENIMIENTO_ACTIVO_PROPIO"



    # =====================================
    # DATOS PRINCIPALES
    # =====================================


    crear_cliente(
        story,
        orden
    )


    crear_vehiculo(
        story,
        orden
    )


    crear_recepcion(
        story,
        orden
    )



    # =====================================
    # INFORME TECNICO
    # =====================================


    crear_diagnostico(
        story,
        orden
    )



    # =====================================
    # TRABAJOS
    # =====================================


    crear_mano_obra(
        story,
        orden
    )


    if not es_interna:
        crear_servicios(
            story,
            orden
        )


    crear_repuestos(
        story,
        orden
    )



    # =====================================
    # CIERRE ECONOMICO
    # =====================================


    if not es_interna:
        crear_totales(
            story,
            orden
        )



    crear_firmas(
        story
    )



    # =====================================
    # QR VALIDACIÓN OT
    # =====================================


    qr = obtener_qr_ot(
        orden
    )


    if qr:


        from reportlab.platypus import Image
        from reportlab.platypus import Spacer


        story.append(
            Spacer(
                1,
                15
            )
        )


        story.append(

            Image(
                qr,
                width=70,
                height=70
            )

        )



    # =====================================
    # GENERAR
    # =====================================


    doc.build(

        story,


        onFirstPage=lambda canvas, doc:

            crear_header(
                canvas,
                doc,
                orden
            ),


        onLaterPages=lambda canvas, doc:

            crear_header(
                canvas,
                doc,
                orden
            ),


    )


    return ruta_pdf
