from enum import Enum


class OTEstados(str, Enum):

    RECEPCION = "Recepción"

    DIAGNOSTICO = "Diagnóstico"

    ESPERA_APROBACION = "Esperando Aprobación"

    APROBADA = "Aprobada"

    EN_REPARACION = "En Reparación"

    CONTROL_CALIDAD = "Control Calidad"

    TERMINADA = "Terminada"

    ENTREGADA = "Entregada"

    CANCELADA = "Cancelada"