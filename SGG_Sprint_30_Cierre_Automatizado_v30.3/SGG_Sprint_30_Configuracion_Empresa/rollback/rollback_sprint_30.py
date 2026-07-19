from pathlib import Path
import shutil, sys

target = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd().resolve()
marker = target / ".sgg_sprint_30_backup"
if not marker.exists():
    raise SystemExit("No se encontró el marcador .sgg_sprint_30_backup")
backup = Path(marker.read_text(encoding="utf-8").strip())
if not backup.exists():
    raise SystemExit(f"No existe el backup: {backup}")

for src in backup.rglob("*"):
    if src.is_file() and src.name != "BACKUP_INFO.txt":
        dst = target / src.relative_to(backup)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

new_files = [
    "backend/app/models/configuracion_empresa.py",
    "backend/app/schemas/configuracion_empresa.py",
    "backend/app/routes/configuracion_empresa.py",
    "frontend-react/src/pages/ConfiguracionEmpresaPage.jsx",
    "frontend-react/src/services/configuracionService.js",
]
for rel in new_files:
    p = target / rel
    if p.exists() and not (backup / rel).exists():
        p.unlink()

marker.unlink(missing_ok=True)
print("Rollback de archivos completado.")
print("Nota: elimina las tablas configuracion_empresa y sucursales solo si deseas revertir también la base de datos.")
