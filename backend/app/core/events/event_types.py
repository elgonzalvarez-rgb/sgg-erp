from enum import Enum


class ERPEvent(str, Enum):

    # ==========================
    # ÓRDENES DE TRABAJO
    # ==========================

    OT_CREADA = "ot_creada"

    OT_ESTADO_CAMBIADO = "ot_estado_cambiado"

    OT_ESPERANDO_APROBACION = "ot_esperando_aprobacion"

    OT_APROBADA = "ot_aprobada"

    OT_RECHAZADA = "ot_rechazada"

    OT_EN_REPARACION = "ot_en_reparacion"

    OT_FINALIZADA = "ot_finalizada"

    OT_ENTREGADA = "ot_entregada"

    # ==========================
    # COMPRAS
    # ==========================

    OC_CREADA = "oc_creada"

    OC_APROBADA = "oc_aprobada"

    OC_RECIBIDA = "oc_recibida"

    # ==========================
    # INVENTARIO
    # ==========================

    STOCK_BAJO = "stock_bajo"

    REPUESTO_INGRESADO = "repuesto_ingresado"

    # ==========================
    # FACTURACIÓN
    # ==========================

    FACTURA_EMITIDA = "factura_emitida"

    PAGO_RECIBIDO = "pago_recibido"

    # ==========================
    # CLIENTES
    # ==========================

    MANTENIMIENTO_PROXIMO = "mantenimiento_proximo"