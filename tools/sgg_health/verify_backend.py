from __future__ import annotations
from pathlib import Path
from common import Check, project_root, python_exe, run

def verify(root: Path) -> list[Check]:
    backend = root / "backend"
    py = python_exe(root)
    checks: list[Check] = []
    ok, out = run([str(py), "-m", "compileall", "-q", "app", "main.py"], backend)
    checks.append(Check("Backend compila", ok, "compileall OK" if ok else out[-1200:]))
    code = "from main import app; p=app.openapi()['paths']; required=['/scheduling/state','/scheduling/capacity']; missing=[x for x in required if x not in p]; print('ROUTES_OK' if not missing else 'MISSING:'+','.join(missing)); raise SystemExit(0 if not missing else 2)"
    ok, out = run([str(py), "-c", code], backend)
    checks.append(Check("Rutas Scheduling", ok, out[-1200:]))
    return checks

if __name__ == "__main__":
    for c in verify(project_root()): print(("[OK] " if c.ok else "[ERROR] ") + c.name + " - " + c.detail)
