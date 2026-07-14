from __future__ import annotations

import argparse
import subprocess
from pathlib import Path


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

    if not backend_python.exists():
        raise SystemExit(f"[ERROR] No existe {backend_python}")

    print("=" * 70)
    print("SGG ERP - VERIFICACION RELEASE 5.3.1")
    print("=" * 70)

    run(
        [str(backend_python), "-c", "import main; print('[OK] MAIN OK')"],
        project_root / "backend",
    )
    run(
        [
            str(backend_python),
            str(project_root / "scripts" / "verificar_sprint_5_3_1.py"),
        ],
        project_root,
    )

    print("")
    print("RELEASE 5.3.1 VERIFICADA CORRECTAMENTE")


if __name__ == "__main__":
    main()
