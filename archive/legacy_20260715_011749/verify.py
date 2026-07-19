from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path


def run(command: list[str], cwd: Path) -> None:
    print("$", " ".join(map(str, command)))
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
    npm = Path(
        shutil.which("npm.cmd")
        or r"C:\Program Files\nodejs\npm.cmd"
    )

    print("=" * 72)
    print("SGG ERP - VERIFICACIÓN RELEASE 5.7.1.1")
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

    print("RELEASE 5.7.1.1 VERIFICADA CORRECTAMENTE")


if __name__ == "__main__":
    main()
