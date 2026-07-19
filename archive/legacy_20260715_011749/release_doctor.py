from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import sqlalchemy as sa


EXPECTED_COLUMNS = {
    "clientes": {
        "region",
        "condicion_pago",
        "observaciones",
        "activo",
    },
    "vehiculos": {
        "tipo_vehiculo",
        "combustible",
        "observaciones",
        "activo",
    },
    "repuestos": {
        "categoria",
        "marca",
        "proveedor",
        "costo",
        "stock_maximo",
        "compatibilidad",
        "lote_serie",
    },
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("project_root")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Falla si aún faltan columnas esperadas.",
    )
    args = parser.parse_args()

    project = Path(args.project_root).resolve()
    backend = project / "backend"

    sys.path.insert(0, str(backend))
    os.chdir(backend)

    from app.database.database import engine

    inspector = sa.inspect(engine)
    missing: list[str] = []

    print("=" * 68)
    print("SGG ERP - RELEASE DOCTOR 5.6.1.1")
    print("=" * 68)

    for table, expected in EXPECTED_COLUMNS.items():
        if not inspector.has_table(table):
            print(f"[ERROR] Tabla ausente: {table}")
            missing.extend(
                f"{table}.{column}"
                for column in sorted(expected)
            )
            continue

        existing = {
            column["name"]
            for column in inspector.get_columns(table)
        }

        print(f"[OK] Tabla {table}")

        for column in sorted(expected):
            if column in existing:
                print(f"  [EXISTE] {column}")
            else:
                print(f"  [FALTA]  {column}")
                missing.append(f"{table}.{column}")

    if args.strict and missing:
        raise SystemExit(
            "[ERROR] Esquema incompleto: "
            + ", ".join(missing)
        )

    if missing:
        print(
            f"[INFO] La migración debe crear {len(missing)} "
            "campo(s)."
        )
    else:
        print("[OK] Esquema de datos maestros completo.")


if __name__ == "__main__":
    main()
