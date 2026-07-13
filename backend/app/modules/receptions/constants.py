from enum import StrEnum


class ReceptionStatus(StrEnum):
    DRAFT = "BORRADOR"
    RECEIVED = "RECIBIDA"
    WORK_ORDER_GENERATED = "OT_GENERADA"
    CANCELLED = "CANCELADA"


class ReceptionPriority(StrEnum):
    NORMAL = "NORMAL"
    MEDIUM = "MEDIA"
    HIGH = "ALTA"
    CRITICAL = "CRITICA"


class ChecklistStatus(StrEnum):
    GOOD = "BUENO"
    OBSERVATION = "OBSERVACION"
    BAD = "MALO"
    NOT_APPLICABLE = "NO_APLICA"


FUEL_LEVELS: tuple[str, ...] = ("VACIO", "1/4", "1/2", "3/4", "LLENO")
