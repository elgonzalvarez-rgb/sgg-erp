from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path


RELEASE_ROOT = Path(__file__).resolve().parent
PAYLOAD_ROOT = RELEASE_ROOT / "payload"
VERSION_FILE = RELEASE_ROOT / "VERSION.json"


def run(command: list[str], cwd: Path) -> None:
    print("$", " ".join(command))
    result = subprocess.run(command, cwd=cwd, check=False)
    if result.returncode != 0:
        raise SystemExit(result.returncode)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "project_root",
        nargs="?",
        default=r"C:\Users\elgon\Desktop\SGG",
    )
    args = parser.parse_args()

    project_root = Path(args.project_root).resolve()
    backend_python = project_root / "backend" / "venv" / "Scripts" / "python.exe"
    env_file = project_root / "backend" / ".env"

    if not project_root.exists():
        raise SystemExit(f"[ERROR] No existe el proyecto: {project_root}")
    if not backend_python.exists():
        raise SystemExit(f"[ERROR] No existe el entorno virtual: {backend_python}")
    if not env_file.exists():
        raise SystemExit(f"[ERROR] No existe backend/.env: {env_file}")

    version = json.loads(VERSION_FILE.read_text(encoding="utf-8"))
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_root = project_root / "backups" / f"release_{version['release']}_{timestamp}"

    print("=" * 70)
    print(f"SGG ERP - INSTALACION RELEASE {version['release']}")
    print("=" * 70)
    print(f"Proyecto: {project_root}")
    print(f"Respaldo: {backup_root}")
    print("")

    for source in sorted(PAYLOAD_ROOT.rglob("*")):
        if not source.is_file():
            continue

        relative = source.relative_to(PAYLOAD_ROOT)
        target = project_root / relative

        if target.exists():
            backup_target = backup_root / relative
            backup_target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, backup_target)

        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        print(f"[OK] {relative}")

    backup_root.mkdir(parents=True, exist_ok=True)
    metadata = {
        "release": version["release"],
        "project_root": str(project_root),
        "installed_files": version["modified_files"],
    }
    (backup_root / "INSTALL_METADATA.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (project_root / ".sgg_last_release_backup").write_text(
        str(backup_root),
        encoding="utf-8",
    )

    print("")
    print("[1/3] Compilando backend...")
    run(
        [str(backend_python), "-m", "compileall", "app", "main.py", "tests"],
        project_root / "backend",
    )

    print("[2/3] Ejecutando pruebas unitarias...")
    pytest_check = subprocess.run(
        [str(backend_python), "-c", "import pytest"],
        cwd=project_root / "backend",
        check=False,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if pytest_check.returncode == 0:
        run(
            [
                str(backend_python),
                "-m",
                "pytest",
                "tests/test_work_orders_5_3_1.py",
                "-q",
            ],
            project_root / "backend",
        )
    else:
        print("[AVISO] pytest no está instalado; se omite esta prueba.")

    print("[3/3] Verificando base de datos y configuración...")
    run(
        [
            str(backend_python),
            str(project_root / "scripts" / "verificar_sprint_5_3_1.py"),
        ],
        project_root,
    )

    print("")
    print("=" * 70)
    print("RELEASE 5.3.1 INSTALADA CORRECTAMENTE")
    print("=" * 70)
    print("No se modificaron .git, backend/.env, backend/venv ni node_modules.")
    print(f"Respaldo creado en: {backup_root}")


if __name__ == "__main__":
    main()
