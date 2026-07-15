from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument(
    "project_root",
    nargs="?",
    default=r"C:\Users\elgon\Desktop\SGG",
)
args = parser.parse_args()

project = Path(args.project_root).resolve()
backend = project / "backend"
python = backend / "venv" / "Scripts" / "python.exe"

commands = [
    [
        str(python),
        "-c",
        "import main; print('[OK] MAIN OK')",
    ],
    [
        str(python),
        "-c",
        (
            "import main; "
            "paths={r.path for r in main.app.routes}; "
            "assert '/work-orders/{work_order_id}/transitions' in paths; "
            "print('[OK] Endpoint transitions registrado')"
        ),
    ],
]

for command in commands:
    result = subprocess.run(command, cwd=backend, check=False)
    if result.returncode != 0:
        raise SystemExit(result.returncode)

print("RELEASE 5.4.2.1 VERIFICADA CORRECTAMENTE")
