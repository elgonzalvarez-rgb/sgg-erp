from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "project_root",
        nargs="?",
        default=r"C:\Users\elgon\Desktop\SGG",
    )
    args = parser.parse_args()

    project_root = Path(args.project_root).resolve()
    pointer = project_root / ".sgg_last_release_backup"

    if not pointer.exists():
        raise SystemExit("[ERROR] No existe información de respaldo.")

    backup_root = Path(pointer.read_text(encoding="utf-8").strip())
    metadata_file = backup_root / "INSTALL_METADATA.json"

    if not backup_root.exists() or not metadata_file.exists():
        raise SystemExit(f"[ERROR] Respaldo inválido: {backup_root}")

    metadata = json.loads(metadata_file.read_text(encoding="utf-8"))

    print("=" * 70)
    print(f"SGG ERP - ROLLBACK RELEASE {metadata['release']}")
    print("=" * 70)

    for rel in metadata["installed_files"]:
        backup_file = backup_root / rel
        target = project_root / rel

        if backup_file.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(backup_file, target)
            print(f"[OK] Restaurado {rel}")
        elif target.exists():
            target.unlink()
            print(f"[OK] Eliminado archivo nuevo {rel}")

    pointer.unlink(missing_ok=True)

    print("")
    print("ROLLBACK COMPLETADO CORRECTAMENTE")


if __name__ == "__main__":
    main()
