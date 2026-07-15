from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path

DEFAULT_NPM = Path(r"C:\Program Files\nodejs\npm.cmd")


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

    project = Path(args.project_root).resolve()
    backend = project / "backend"
    frontend = project / "frontend-react"
    python = backend / "venv" / "Scripts" / "python.exe"

    npm_value = shutil.which("npm.cmd")
    npm = Path(npm_value) if npm_value else DEFAULT_NPM

    print("=" * 72)
    print("SGG ERP - VERIFICACIÓN RELEASE 5.4.3.3")
    print("=" * 72)

    run(
        [str(python), "-c", "import main; print('[OK] MAIN OK')"],
        backend,
    )
    run(
        [
            str(python),
            str(Path(__file__).resolve().parent / "verify_routes.py"),
            str(project),
        ],
        project,
    )
    run([str(npm), "run", "build"], frontend)

    print("")
    print("RELEASE 5.4.3.3 VERIFICADA CORRECTAMENTE")


if __name__ == "__main__":
    main()
