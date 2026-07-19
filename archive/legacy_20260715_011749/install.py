from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PAYLOAD = ROOT / "payload"
VERSION = json.loads(
    (ROOT / "VERSION.json").read_text(encoding="utf-8")
)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(command: list[str], cwd: Path, label: str) -> None:
    print("$", " ".join(map(str, command)))
    result = subprocess.run(command, cwd=cwd, check=False)

    if result.returncode != 0:
        raise RuntimeError(
            f"{label} falló con código {result.returncode}."
        )


def patch_main(main_path: Path) -> None:
    text = main_path.read_text(encoding="utf-8")

    import_line = (
        "from app.modules.purchasing.api "
        "import router as purchasing_router"
    )

    if import_line not in text:
        anchors = [
            (
                "from app.modules.quotes.api "
                "import router as quotes_router"
            ),
            (
                "from app.modules.master_data.api "
                "import router as master_data_router"
            ),
        ]

        anchor = next(
            (item for item in anchors if item in text),
            None,
        )

        if anchor is None:
            raise RuntimeError(
                "No se encontró un punto seguro para importar "
                "purchasing_router en main.py."
            )

        text = text.replace(
            anchor,
            f"{anchor}\n{import_line}",
            1,
        )

    if "    purchasing_router," not in text:
        anchors = [
            "    quotes_router,",
            "    master_data_router,",
            "    work_orders_router,",
        ]

        anchor = next(
            (item for item in anchors if item in text),
            None,
        )

        if anchor is None:
            raise RuntimeError(
                "No se encontró el bloque routers en main.py."
            )

        text = text.replace(
            anchor,
            f"{anchor}\n    purchasing_router,",
            1,
        )

    main_path.write_text(
        text,
        encoding="utf-8",
    )


def validate_package() -> None:
    missing: list[str] = []

    for relative in VERSION["modified_files"]:
        source = PAYLOAD / relative

        if not source.is_file():
            missing.append(relative)

    if missing:
        raise SystemExit(
            "[ERROR] Payload incompleto: "
            + ", ".join(missing)
        )

    print(
        f"[OK] Payload aislado: "
        f"{len(VERSION['modified_files'])} archivo(s)."
    )


def restore_files(
    project: Path,
    backup: Path,
    installed_files: list[str],
) -> None:
    print("[ROLLBACK AUTOMÁTICO] Restaurando archivos...")

    for relative in installed_files:
        source = backup / relative
        target = project / relative

        if source.exists():
            target.parent.mkdir(
                parents=True,
                exist_ok=True,
            )
            shutil.copy2(source, target)
        elif target.exists():
            target.unlink()

    print("[OK] Archivos restaurados.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "project_root",
        nargs="?",
        default=r"C:\Users\elgon\Desktop\SGG",
    )
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    project = Path(args.project_root).resolve()
    backend = project / "backend"
    frontend = project / "frontend-react"
    python = backend / "venv" / "Scripts" / "python.exe"
    npm = Path(
        shutil.which("npm.cmd")
        or r"C:\Program Files\nodejs\npm.cmd"
    )
    main_path = backend / "main.py"

    if not python.exists():
        raise SystemExit(f"[ERROR] No existe {python}")

    if not npm.exists():
        raise SystemExit(f"[ERROR] No existe {npm}")

    if not main_path.exists():
        raise SystemExit(f"[ERROR] No existe {main_path}")

    print("=" * 72)
    print(
        "SGG ERP - INSTALACIÓN CERTIFICADA "
        "RELEASE 5.7.1.1"
    )
    print("=" * 72)

    validate_package()

    mismatches: list[str] = []

    for relative, expected in VERSION["baseline_sha256"].items():
        target = project / relative

        if not target.exists() or digest(target) != expected:
            mismatches.append(relative)

    if mismatches and not args.force:
        print(
            "[ERROR] El proyecto no coincide exactamente "
            "con la base 5.7.0:"
        )

        for item in mismatches:
            print(f"  - {item}")

        print("No se copió ningún archivo.")
        print(
            "Usa INSTALAR_FORZADO.bat únicamente si "
            "la 5.7.0 fue instalada y esos cambios son "
            "intencionales."
        )
        raise SystemExit(2)

    backup = (
        project
        / "backups"
        / f"release_5.7.1.1_{datetime.now():%Y%m%d_%H%M%S}"
    )

    installed_files = list(VERSION["modified_files"])
    installed_files.append("backend/main.py")

    for relative in installed_files:
        source = project / relative

        if source.exists():
            destination = backup / relative
            destination.parent.mkdir(
                parents=True,
                exist_ok=True,
            )
            shutil.copy2(source, destination)

    backup.mkdir(parents=True, exist_ok=True)
    (backup / "INSTALL_METADATA.json").write_text(
        json.dumps(
            {
                "release": VERSION["release"],
                "installed_files": installed_files,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    try:
        # IMPORTANTE: copiar solo el manifiesto declarado.
        # No se usa rglob para impedir que un payload viejo
        # o contaminado agregue archivos fuera de alcance.
        for relative in VERSION["modified_files"]:
            source = PAYLOAD / relative
            target = project / relative

            target.parent.mkdir(
                parents=True,
                exist_ok=True,
            )
            shutil.copy2(source, target)
            print(f"[OK] {relative}")

        patch_main(main_path)
        print(
            "[OK] purchasing_router registrado "
            "en backend/main.py"
        )

        run(
            [
                str(python),
                "-m",
                "alembic",
                "upgrade",
                "head",
            ],
            backend,
            "Migración Alembic",
        )

        run(
            [
                str(python),
                "-m",
                "compileall",
                "app",
                "main.py",
            ],
            backend,
            "Compilación backend",
        )

        run(
            [
                str(python),
                "-c",
                "import main; print('[OK] MAIN OK')",
            ],
            backend,
            "Import main",
        )

        run(
            [
                str(python),
                str(ROOT / "verify_routes.py"),
                str(project),
            ],
            project,
            "Verificación API",
        )

        run(
            [str(npm), "run", "build"],
            frontend,
            "Build React",
        )

    except Exception as error:
        restore_files(
            project,
            backup,
            installed_files,
        )

        raise SystemExit(
            f"[ERROR] Instalación cancelada: {error}"
        ) from error

    (project / ".sgg_last_release_backup").write_text(
        str(backup),
        encoding="utf-8",
    )

    print("")
    print(
        "RELEASE 5.7.1.1 INSTALADA Y "
        "VALIDADA CORRECTAMENTE"
    )
    print(f"Respaldo: {backup}")


if __name__ == "__main__":
    main()
