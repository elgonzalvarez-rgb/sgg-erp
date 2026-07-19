from pathlib import Path
import sys, py_compile

target = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd().resolve()
checks = [
    target/"backend/app/models/configuracion_empresa.py",
    target/"backend/app/schemas/configuracion_empresa.py",
    target/"backend/app/routes/configuracion_empresa.py",
    target/"frontend-react/src/pages/ConfiguracionEmpresaPage.jsx",
    target/"frontend-react/src/services/configuracionService.js",
]
errors = []
for p in checks:
    if not p.exists():
        errors.append(f"FALTA: {p}")
for p in checks[:3]:
    if p.exists():
        try:
            py_compile.compile(str(p), doraise=True)
        except Exception as e:
            errors.append(f"PYTHON: {p.name}: {e}")
main = target/"backend/main.py"
if main.exists() and "configuracion_empresa.router" not in main.read_text(encoding="utf-8"):
    errors.append("main.py no incluye configuracion_empresa.router")
if errors:
    print("\n".join(errors))
    raise SystemExit(1)
print("OK: Sprint 30 instalado y archivos Python compilables.")
