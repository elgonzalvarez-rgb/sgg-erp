from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAYLOAD = ROOT / "payload"
VERSION = json.loads((ROOT / "VERSION.json").read_text(encoding="utf-8"))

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

if not python.exists():
    raise SystemExit(f"[ERROR] No existe {python}")

backup = (
    project
    / "backups"
    / f"release_5.4.2.1_{datetime.now():%Y%m%d_%H%M%S}"
)

installed_files = []

for source in sorted(PAYLOAD.rglob("*")):
    if not source.is_file():
        continue

    relative = source.relative_to(PAYLOAD)
    target = project / relative

    if target.exists():
        backup_target = backup / relative
        backup_target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, backup_target)

    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    installed_files.append(str(relative))
    print(f"[OK] {relative}")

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
(project / ".sgg_last_release_backup").write_text(
    str(backup),
    encoding="utf-8",
)

print("[1/3] Compilando módulo work_orders...")
result = subprocess.run(
    [
        str(python),
        "-m",
        "compileall",
        "app/modules/work_orders",
    ],
    cwd=backend,
    check=False,
)
if result.returncode != 0:
    raise SystemExit(result.returncode)

print("[2/3] Verificando import principal...")
result = subprocess.run(
    [
        str(python),
        "-c",
        "import main; print('[OK] MAIN OK')",
    ],
    cwd=backend,
    check=False,
)
if result.returncode != 0:
    raise SystemExit(result.returncode)

print("[3/3] Verificando endpoint transitions...")
result = subprocess.run(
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
    cwd=backend,
    check=False,
)
if result.returncode != 0:
    raise SystemExit(result.returncode)

print("")
print("RELEASE 5.4.2.1 INSTALADA CORRECTAMENTE")
print(f"Respaldo: {backup}")
