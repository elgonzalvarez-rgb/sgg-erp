from enum import StrEnum


class QuoteStatus(StrEnum):
    DRAFT = "BORRADOR"
    SENT = "ENVIADA"
    APPROVED = "APROBADA"
    REJECTED = "RECHAZADA"


class QuoteItemType(StrEnum):
    LABOR = "MANO_OBRA"
    PART = "REPUESTO"
    SERVICE = "SERVICIO"
