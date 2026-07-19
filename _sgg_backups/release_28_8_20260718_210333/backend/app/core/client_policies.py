import re


ECOSER_RUT = "967298204"
INTERNAL_OPERATION = "MANTENIMIENTO_ACTIVO_PROPIO"
COMMERCIAL_OPERATION = "SERVICIO_COMERCIAL"


def normalize_rut(value: str | None) -> str:
    return re.sub(r"[^0-9K]", "", str(value or "").upper())


def is_ecoser(client) -> bool:
    return normalize_rut(getattr(client, "rut", None)) == ECOSER_RUT


def operation_mode(client) -> str:
    return INTERNAL_OPERATION if is_ecoser(client) else COMMERCIAL_OPERATION
