from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


REQUIRED_ROUTES = {
    "/quotes/{quote_id}/pdf",
    "/quotes/{quote_id}/duplicate",
    "/quotes/{quote_id}/history",
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("project_root")
    args = parser.parse_args()

    project = Path(args.project_root).resolve()
    backend = project / "backend"

    if not backend.exists():
        raise SystemExit(f"[ERROR] No existe el backend: {backend}")

    if str(backend) not in sys.path:
        sys.path.insert(0, str(backend))

    os.chdir(backend)

    import main as sgg_main
    from app.modules.quotes.api import router as quotes_router

    # FastAPI 0.115+ conserva routers incluidos como _IncludedRouter.
    # El esquema OpenAPI es la fuente oficial de rutas realmente publicadas.
    schema = sgg_main.app.openapi()
    registered_paths = set(schema.get("paths", {}).keys())
    missing_routes = REQUIRED_ROUTES - registered_paths

    if missing_routes:
        # Diagnóstico adicional: confirma que el router de cotizaciones
        # contiene las rutas esperadas, aunque main no lo haya registrado.
        quote_paths = {
            getattr(route, "path", "")
            for route in quotes_router.routes
            if getattr(route, "path", "")
        }

        missing_text = ", ".join(sorted(missing_routes))
        available_quotes = ", ".join(sorted(quote_paths)) or "(ninguna)"

        raise SystemExit(
            "[ERROR] Rutas faltantes en OpenAPI: "
            f"{missing_text}\n"
            "Rutas presentes en quotes_router: "
            f"{available_quotes}"
        )

    print("[OK] Rutas 5.4.3.3 publicadas en OpenAPI")


if __name__ == "__main__":
    main()
