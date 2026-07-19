"""Verifica plantilla guiada y protección administrativa de Release 27.5."""

from pathlib import Path
from zipfile import ZipFile


BACKEND = Path(__file__).resolve().parents[1]
PROJECT = BACKEND.parent
TEMPLATE = BACKEND / "app" / "assets" / "imports" / "PLANTILLA_IMPORTACION_SGG.xlsx"


def main() -> None:
    if not TEMPLATE.exists():
        raise SystemExit("No se encontró la plantilla oficial de importación.")

    with ZipFile(TEMPLATE) as workbook:
        names = set(workbook.namelist())
        required_parts = {"xl/workbook.xml", "[Content_Types].xml"}
        if not required_parts.issubset(names):
            raise SystemExit("La plantilla no posee una estructura XLSX válida.")
        workbook_xml = workbook.read("xl/workbook.xml").decode("utf-8")
        for sheet in ("INSTRUCCIONES", "CLIENTES", "VEHICULOS", "REPUESTOS"):
            if f'name="{sheet}"' not in workbook_xml:
                raise SystemExit(f"Falta la hoja obligatoria {sheet}.")

    api_source = (BACKEND / "app" / "modules" / "master_data" / "api.py").read_text(
        encoding="utf-8"
    )
    if 'require_permissions("settings.manage")' not in api_source:
        raise SystemExit("La importación no está protegida con settings.manage.")

    router_source = (
        PROJECT / "frontend-react" / "src" / "router" / "AppRouter.jsx"
    ).read_text(encoding="utf-8")
    if '<PermissionRoute permission="settings.manage" />' not in router_source:
        raise SystemExit("La ruta frontend de importación no está protegida.")

    print("OK: plantilla guiada y seguridad de importación 27.5 verificadas.")


if __name__ == "__main__":
    main()
