from app.modules.work_orders.constants import (
    ALLOWED_TRANSITIONS,
    TERMINAL_STATUSES,
    WorkOrderStatus,
)


def test_pilot_happy_path_is_supported():
    path = (
        WorkOrderStatus.RECEPTION.value,
        WorkOrderStatus.DIAGNOSIS.value,
        WorkOrderStatus.QUOTATION.value,
        WorkOrderStatus.WAITING_APPROVAL.value,
        WorkOrderStatus.IN_REPAIR.value,
        WorkOrderStatus.QUALITY_CONTROL.value,
        WorkOrderStatus.COMPLETED.value,
        WorkOrderStatus.DELIVERED.value,
    )

    for current, target in zip(path, path[1:]):
        assert target in ALLOWED_TRANSITIONS[current], (current, target)


def test_terminal_orders_cannot_transition():
    for status in TERMINAL_STATUSES:
        assert ALLOWED_TRANSITIONS[status] == set()


def test_quality_control_can_return_to_repair():
    assert (
        WorkOrderStatus.IN_REPAIR.value
        in ALLOWED_TRANSITIONS[WorkOrderStatus.QUALITY_CONTROL.value]
    )
