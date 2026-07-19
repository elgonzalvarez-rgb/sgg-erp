"""Verificación autónoma del contrato de estados crítico de SGG 27.3."""

from pathlib import Path
import sys

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.modules.work_orders.constants import ALLOWED_TRANSITIONS, TERMINAL_STATUSES, WorkOrderStatus


def main() -> None:
    path = [
        WorkOrderStatus.RECEPTION.value,
        WorkOrderStatus.DIAGNOSIS.value,
        WorkOrderStatus.QUOTATION.value,
        WorkOrderStatus.WAITING_APPROVAL.value,
        WorkOrderStatus.IN_REPAIR.value,
        WorkOrderStatus.QUALITY_CONTROL.value,
        WorkOrderStatus.COMPLETED.value,
        WorkOrderStatus.DELIVERED.value,
    ]
    for current, target in zip(path, path[1:]):
        if target not in ALLOWED_TRANSITIONS[current]:
            raise SystemExit(f"Transición crítica ausente: {current} -> {target}")
    for status in TERMINAL_STATUSES:
        if ALLOWED_TRANSITIONS[status]:
            raise SystemExit(f"Estado terminal con salidas habilitadas: {status}")
    print("OK: contrato integral de OT 27.3 verificado.")


if __name__ == "__main__":
    main()
