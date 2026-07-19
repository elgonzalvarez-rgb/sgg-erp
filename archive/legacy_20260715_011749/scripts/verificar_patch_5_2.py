from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = PROJECT_ROOT / "backend"

if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from main import app  # noqa: E402


def main() -> None:
    paths = set(app.openapi()["paths"])

    expected = {
        "/receptions/",
        "/work-orders/",
        "/work-orders/mechanics",
        "/work-orders/{work_order_id}",
        "/work-orders/{work_order_id}/labor",
        "/work-orders/{work_order_id}/parts",
    }
    forbidden_prefixes = ("/ordenes-trabajo", "/recepciones")

    missing = sorted(expected - paths)
    forbidden = sorted(
        path for path in paths if path.startswith(forbidden_prefixes)
    )

    page = (
        PROJECT_ROOT
        / "frontend-react"
        / "src"
        / "pages"
        / "ordenes"
        / "OrdenDetallePage.jsx"
    )
    page_text = page.read_text(encoding="utf-8")

    errors: list[str] = []
    if missing:
        errors.append("Faltan rutas: " + ", ".join(missing))
    if forbidden:
        errors.append("Persisten rutas heredadas: " + ", ".join(forbidden))
    if "DeleteOutlineIcon" in page_text:
        errors.append("OrdenDetallePage.jsx todavía contiene DeleteOutlineIcon")
    if 'status === 401' not in page_text:
        errors.append("Falta manejo explícito de sesión expirada en OrdenDetallePage.jsx")

    print("=" * 64)
    print("SGG ERP - VERIFICACIÓN PATCH 5.2")
    print("=" * 64)

    if errors:
        for error in errors:
            print(f"[ERROR] {error}")
        raise SystemExit(1)

    print("[OK] API oficial /receptions/")
    print("[OK] API oficial /work-orders/")
    print("[OK] Routers heredados fuera de Swagger")
    print("[OK] Repositorio de OT importable")
    print("[OK] Icono Delete corregido")
    print("[OK] Sesión expirada diferenciada de OT inexistente")
    print("")
    print("Patch 5.2 verificado correctamente.")


if __name__ == "__main__":
    main()
