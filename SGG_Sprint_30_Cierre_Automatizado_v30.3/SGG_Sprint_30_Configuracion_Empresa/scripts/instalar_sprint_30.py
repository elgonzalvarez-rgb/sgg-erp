from pathlib import Path
import shutil
import sys
import datetime
import re
import time

PACKAGE = Path(__file__).resolve().parents[1]
SOURCE = PACKAGE / "instalar_aqui"
TARGET = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd().resolve()
STAMP = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
BACKUP = TARGET / f"_backup_sprint_30_{STAMP}"

required = [TARGET / "backend", TARGET / "frontend-react"]
missing = [str(p) for p in required if not p.exists()]
if missing:
    raise SystemExit(
        "ERROR: ejecuta el instalador indicando la carpeta raíz de SGG. "
        "Faltan: " + ", ".join(missing)
    )

# Solo se copia el payload funcional. Los BAT/PS1 del paquete no se copian
# dentro de SGG porque Windows puede mantenerlos abiertos durante la ejecución.
PAYLOAD_ROOTS = [
    SOURCE / "backend",
    SOURCE / "frontend-react",
]

def copy_retry(src: Path, dst: Path, attempts: int = 5, delay: float = 0.8):
    last_error = None
    for attempt in range(1, attempts + 1):
        try:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            return
        except PermissionError as exc:
            last_error = exc
            if attempt < attempts:
                time.sleep(delay)
    raise PermissionError(
        f"No fue posible copiar después de {attempts} intentos:\n"
        f"  ORIGEN: {src}\n"
        f"  DESTINO: {dst}\n"
        f"Cierra VS Code, Vite, Uvicorn o cualquier programa que use ese archivo.\n"
        f"Detalle: {last_error}"
    )

def backup_file(dst: Path):
    if dst.exists():
        backup = BACKUP / dst.relative_to(TARGET)
        backup.parent.mkdir(parents=True, exist_ok=True)
        copy_retry(dst, backup)

def copy_with_backup(src: Path, dst: Path):
    backup_file(dst)
    copy_retry(src, dst)

for payload_root in PAYLOAD_ROOTS:
    if not payload_root.exists():
        continue
    for src in payload_root.rglob("*"):
        if not src.is_file():
            continue
        if src.name == "migrations_sprint_30.sql":
            continue
        relative = src.relative_to(SOURCE)
        copy_with_backup(src, TARGET / relative)

# Integración protegida de main.py
main = TARGET / "backend" / "main.py"
if main.exists():
    txt = main.read_text(encoding="utf-8")
    changed = False
    imp = "from app.routes import configuracion_empresa"
    inc = "app.include_router(configuracion_empresa.router)"

    if imp not in txt:
        lines = txt.splitlines()
        indexes = [
            i for i, line in enumerate(lines)
            if line.startswith("from app.routes") or line.startswith("import ")
        ]
        insert_at = (max(indexes) + 1) if indexes else 0
        lines.insert(insert_at, imp)
        txt = "\n".join(lines) + "\n"
        changed = True

    if inc not in txt:
        matches = list(re.finditer(r"^app\.include_router\(.*$", txt, flags=re.M))
        pos = matches[-1].end() if matches else len(txt)
        txt = txt[:pos] + "\n" + inc + txt[pos:]
        changed = True

    if changed:
        backup_file(main)
        main.write_text(txt, encoding="utf-8")

models_init = TARGET / "backend" / "app" / "models" / "__init__.py"
if models_init.exists():
    txt = models_init.read_text(encoding="utf-8")
    line = "from app.models.configuracion_empresa import ConfiguracionEmpresa, Sucursal"
    if line not in txt:
        backup_file(models_init)
        models_init.write_text(txt.rstrip() + "\n" + line + "\n", encoding="utf-8")

BACKUP.mkdir(parents=True, exist_ok=True)
(BACKUP / "BACKUP_INFO.txt").write_text(
    f"Backup Sprint 30 creado {STAMP}\n",
    encoding="utf-8"
)
(TARGET / ".sgg_sprint_30_backup").write_text(str(BACKUP), encoding="utf-8")

print("Archivos Sprint 30 instalados correctamente.")
print("Backup:", BACKUP)
print("SIGUIENTE: aplicar migración y ejecutar verificación automática.")
