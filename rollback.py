from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument(
    "project_root",
    nargs="?",
    default=r"C:\Users\elgon\Desktop\SGG",
)
args = parser.parse_args()

project = Path(args.project_root).resolve()
pointer = project / ".sgg_last_release_backup"

if not pointer.exists():
    raise SystemExit("[ERROR] No existe información de respaldo.")

backup = Path(pointer.read_text(encoding="utf-8").strip())
metadata_file = backup / "INSTALL_METADATA.json"

if not metadata_file.exists():
    raise SystemExit("[ERROR] El respaldo no contiene metadatos.")

metadata = json.loads(metadata_file.read_text(encoding="utf-8"))

for relative in metadata["installed_files"]:
    source = backup / relative
    target = project / relative

    if source.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        print(f"[OK] Restaurado {relative}")
    elif target.exists():
        target.unlink()
        print(f"[OK] Eliminado {relative}")

pointer.unlink(missing_ok=True)
print("ROLLBACK 5.4.3 COMPLETADO CORRECTAMENTE")
