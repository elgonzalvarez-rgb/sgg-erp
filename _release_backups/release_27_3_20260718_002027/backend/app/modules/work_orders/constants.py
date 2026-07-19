from enum import StrEnum


class WorkOrderStatus(StrEnum):
    RECEPTION = "Recepción"
    DIAGNOSIS = "Diagnóstico"
    QUOTATION = "Cotización"
    WAITING_APPROVAL = "Esperando aprobación"
    IN_REPAIR = "En reparación"
    WAITING_PARTS = "Esperando repuestos"
    PAUSED = "Pausada"
    QUALITY_CONTROL = "Control de calidad"
    COMPLETED = "Terminada"
    DELIVERED = "Entregada"
    CANCELLED = "Cancelada"


class WorkOrderPriority(StrEnum):
    NORMAL = "Normal"
    MEDIUM = "Media"
    HIGH = "Alta"
    CRITICAL = "Crítica"


ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    WorkOrderStatus.RECEPTION.value: {
        WorkOrderStatus.DIAGNOSIS.value,
        WorkOrderStatus.CANCELLED.value,
    },
    WorkOrderStatus.DIAGNOSIS.value: {
        WorkOrderStatus.QUOTATION.value,
        WorkOrderStatus.IN_REPAIR.value,
        WorkOrderStatus.PAUSED.value,
        WorkOrderStatus.CANCELLED.value,
    },
    WorkOrderStatus.QUOTATION.value: {
        WorkOrderStatus.WAITING_APPROVAL.value,
        WorkOrderStatus.IN_REPAIR.value,
        WorkOrderStatus.CANCELLED.value,
    },
    WorkOrderStatus.WAITING_APPROVAL.value: {
        WorkOrderStatus.IN_REPAIR.value,
        WorkOrderStatus.CANCELLED.value,
    },
    WorkOrderStatus.IN_REPAIR.value: {
        WorkOrderStatus.WAITING_PARTS.value,
        WorkOrderStatus.PAUSED.value,
        WorkOrderStatus.QUALITY_CONTROL.value,
        WorkOrderStatus.CANCELLED.value,
    },
    WorkOrderStatus.WAITING_PARTS.value: {
        WorkOrderStatus.IN_REPAIR.value,
        WorkOrderStatus.CANCELLED.value,
    },
    WorkOrderStatus.PAUSED.value: {
        WorkOrderStatus.DIAGNOSIS.value,
        WorkOrderStatus.IN_REPAIR.value,
        WorkOrderStatus.CANCELLED.value,
    },
    WorkOrderStatus.QUALITY_CONTROL.value: {
        WorkOrderStatus.IN_REPAIR.value,
        WorkOrderStatus.COMPLETED.value,
    },
    WorkOrderStatus.COMPLETED.value: {
        WorkOrderStatus.DELIVERED.value,
        WorkOrderStatus.IN_REPAIR.value,
    },
    WorkOrderStatus.DELIVERED.value: set(),
    WorkOrderStatus.CANCELLED.value: set(),
}


TERMINAL_STATUSES: frozenset[str] = frozenset(
    {
        WorkOrderStatus.DELIVERED.value,
        WorkOrderStatus.CANCELLED.value,
    }
)


COMMENT_REQUIRED_STATUSES: frozenset[str] = frozenset(
    {
        WorkOrderStatus.PAUSED.value,
        WorkOrderStatus.CANCELLED.value,
        WorkOrderStatus.WAITING_PARTS.value,
    }
)


STATUS_ORDER: tuple[str, ...] = (
    WorkOrderStatus.RECEPTION.value,
    WorkOrderStatus.DIAGNOSIS.value,
    WorkOrderStatus.QUOTATION.value,
    WorkOrderStatus.WAITING_APPROVAL.value,
    WorkOrderStatus.IN_REPAIR.value,
    WorkOrderStatus.WAITING_PARTS.value,
    WorkOrderStatus.PAUSED.value,
    WorkOrderStatus.QUALITY_CONTROL.value,
    WorkOrderStatus.COMPLETED.value,
    WorkOrderStatus.DELIVERED.value,
)
