from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAYLOAD = ROOT / "payload"
VERSION = json.loads((ROOT / "VERSION.json").read_text(encoding="utf-8"))
DEFAULT_NPM = Path(r"C:\Program Files\nodejs\npm.cmd")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def find_npm() -> Path:
    found = shutil.which("npm.cmd")
    if found:
        return Path(found)
    if DEFAULT_NPM.exists():
        return DEFAULT_NPM
    raise SystemExit("[ERROR] No se encontró npm.cmd. Ejecuta: where npm")


def run(command: list[str], cwd: Path, label: str) -> None:
    print("$", " ".join(command))
    result = subprocess.run(command, cwd=cwd, check=False)
    if result.returncode != 0:
        raise RuntimeError(
            f"{label} falló con código {result.returncode}."
        )


def restore(project: Path, backup: Path, installed_files: list[str]) -> None:
    print("")
    print("[ROLLBACK AUTOMÁTICO] Restaurando estado anterior...")

    for relative in installed_files:
        source = backup / relative
        target = project / relative

        if source.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
        elif target.exists():
            target.unlink()

    print("[OK] Estado anterior restaurado.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "project_root",
        nargs="?",
        default=r"C:\Users\elgon\Desktop\SGG",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Instala aunque los archivos actuales no coincidan con la base auditada.",
    )
    args = parser.parse_args()

    project = Path(args.project_root).resolve()
    backend = project / "backend"
    frontend = project / "frontend-react"
    python = backend / "venv" / "Scripts" / "python.exe"
    npm = find_npm()

    if not python.exists():
        raise SystemExit(f"[ERROR] No existe {python}")
    if not (backend / ".env").exists():
        raise SystemExit("[ERROR] No existe backend/.env")
    if not (frontend / "package.json").exists():
        raise SystemExit("[ERROR] No existe frontend-react/package.json")

    print("=" * 72)
    print("SGG ERP - INSTALACIÓN CERTIFICADA RELEASE 5.4.3.3")
    print("=" * 72)
    print(f"Proyecto: {project}")
    print(f"Python:   {python}")
    print(f"npm:      {npm}")
    print("")

    print("[1/6] Validando estado base...")
    mismatches = []

    for relative, expected in VERSION["baseline_sha256"].items():
        target = project / relative

        if not target.exists():
            mismatches.append(f"{relative}: no existe")
            continue

        current = digest(target)
        if current != expected:
            mismatches.append(f"{relative}: fue modificado")

    if mismatches and not args.force:
        print("[ERROR] El proyecto no coincide con la base auditada:")
        for item in mismatches:
            print(f"  - {item}")
        print("")
        print("No se copió ningún archivo.")
        print("Revisa los cambios o ejecuta INSTALAR_FORZADO.bat si son intencionales.")
        raise SystemExit(2)

    if mismatches:
        print("[AVISO] Se continúa en modo forzado:")
        for item in mismatches:
            print(f"  - {item}")
    else:
        print("[OK] Base compatible.")

    print("[2/6] Validando payload...")
    run(
        [
            str(python),
            "-m",
            "compileall",
            str(PAYLOAD / "backend/app"),
        ],
        backend,
        "Compilación del payload Python",
    )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = project / "backups" / f"release_5.4.3.3_{timestamp}"
    installed_files = VERSION["modified_files"]

    print("[3/6] Creando respaldo...")
    for relative in installed_files:
        source = project / relative
        if source.exists():
            destination = backup / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)

    backup.mkdir(parents=True, exist_ok=True)
    (backup / "INSTALL_METADATA.json").write_text(
        json.dumps(
            {
                "release": VERSION["release"],
                "installed_files": installed_files,
                "installed_at": datetime.now().isoformat(),
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print(f"[OK] Respaldo: {backup}")

    try:
        print("[4/6] Instalando payload mínimo...")
        for relative in installed_files:
            source = PAYLOAD / relative
            target = project / relative

            target.parent.mkdir(parents=True, exist_ok=True)

            with tempfile.NamedTemporaryFile(
                delete=False,
                dir=target.parent,
                prefix=f".{target.name}.",
                suffix=".tmp",
            ) as handle:
                temporary = Path(handle.name)

            shutil.copy2(source, temporary)
            os.replace(temporary, target)
            print(f"[OK] {relative}")

        print("[5/6] Validando backend y rutas...")
        run(
            [str(python), "-m", "compileall", "app", "main.py"],
            backend,
            "Compilación backend",
        )
        run(
            [str(python), "-c", "import main; print('[OK] MAIN OK')"],
            backend,
            "Import de main",
        )
        run(
            [
                str(python),
                str(ROOT / "verify_routes.py"),
                str(project),
            ],
            project,
            "Verificación de rutas",
        )

        print("[6/6] Compilando frontend...")
        run(
            [str(npm), "run", "build"],
            frontend,
            "Build React",
        )

    except Exception as error:
        restore(project, backup, installed_files)
        raise SystemExit(f"[ERROR] Instalación cancelada: {error}") from error

    (project / ".sgg_last_release_backup").write_text(
        str(backup),
        encoding="utf-8",
    )

    print("")
    print("=" * 72)
    print("RELEASE 5.4.3.3 INSTALADA Y VALIDADA CORRECTAMENTE")
    print("=" * 72)
    print("No se modificaron .git, .env, venv, node_modules ni la base de datos.")
    print(f"Respaldo: {backup}")


if __name__ == "__main__":
    main()
