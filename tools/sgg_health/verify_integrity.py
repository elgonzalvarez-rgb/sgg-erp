from __future__ import annotations
from pathlib import Path
from common import Check, project_root

REQUIRED = [
    "backend/main.py",
    "backend/app/modules/scheduling/api.py",
    "backend/app/modules/scheduling/models.py",
    "backend/app/modules/scheduling/repository.py",
    "backend/app/modules/scheduling/schemas.py",
    "backend/app/modules/scheduling/service.py",
    "backend/migrations/versions/20260716_0023_scheduling_persistence.py",
    "frontend-react/src/api/schedulingApi.js",
    "frontend-react/src/pages/agenda/AgendaPage.jsx",
]

def verify(root: Path) -> list[Check]:
    missing = [rel for rel in REQUIRED if not (root / rel).exists()]
    return [Check("Integridad Release 7.4.0", not missing, "OK" if not missing else "Faltan: " + ", ".join(missing))]

if __name__ == "__main__":
    root = project_root()
    for c in verify(root): print(("[OK] " if c.ok else "[ERROR] ") + c.name + " - " + c.detail)
