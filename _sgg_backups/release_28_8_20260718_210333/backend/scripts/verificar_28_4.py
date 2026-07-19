from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CHECKS = {
    "cierre financiero backend": ("app/modules/work_orders/service.py", "def close_financial"),
    "reserva atómica": ("app/modules/inventory_integration/service.py", "commit: bool = True"),
    "solicitud por faltante": ("app/modules/inventory_integration/service.py", "def request_shortage"),
    "API cierre financiero": ("app/modules/work_orders/api.py", "/financial-closure"),
    "migración Pro": ("scripts/migrar_28_4.py", "uq_inventory_reservation_reserved"),
}


def main():
    failed = []
    for label, (relative, needle) in CHECKS.items():
        path = ROOT / relative
        if not path.exists() or needle not in path.read_text(encoding="utf-8"):
            failed.append(label)
    if failed:
        raise SystemExit("Faltan controles 28.4: " + ", ".join(failed))
    print("Verificacion 28.4 correcta: ciclo comercial e inventario conectados.")


if __name__ == "__main__":
    main()
