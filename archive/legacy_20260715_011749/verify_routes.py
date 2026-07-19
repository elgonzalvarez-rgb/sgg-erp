from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

REQUIRED = {
    "/purchasing/purchase-orders",
    "/purchasing/purchase-orders/{order_id}",
    "/purchasing/purchase-orders/{order_id}/send",
    "/purchasing/purchase-orders/{order_id}/approve",
    "/purchasing/purchase-orders/{order_id}/cancel",
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("project_root")
    args = parser.parse_args()

    project = Path(args.project_root).resolve()
    backend = project / "backend"
    sys.path.insert(0, str(backend))
    os.chdir(backend)

    import main as sgg_main

    paths = set(sgg_main.app.openapi().get("paths", {}).keys())
    missing = REQUIRED - paths

    if missing:
        raise SystemExit(
            "[ERROR] Rutas faltantes: "
            + ", ".join(sorted(missing))
        )

    print("[OK] API Órdenes de Compra 5.7.1.1 publicada en OpenAPI")


if __name__ == "__main__":
    main()
