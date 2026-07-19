from __future__ import annotations
from pathlib import Path
from common import Check, project_root, python_exe, run

def verify(root: Path) -> list[Check]:
    backend = root / "backend"
    py = python_exe(root)
    code = r'''
from sqlalchemy import inspect, text
from app.database.database import engine
required={"workshop_resources","schedule_events","schedule_event_history"}
with engine.connect() as conn:
    conn.execute(text("SELECT 1"))
    names=set(inspect(conn).get_table_names())
    missing=sorted(required-names)
    print("DB_OK" if not missing else "MISSING:"+",".join(missing))
    raise SystemExit(0 if not missing else 3)
'''
    ok, out = run([str(py), "-c", code], backend)
    checks=[Check("PostgreSQL y tablas Scheduling", ok, out[-1500:])]
    ok2, out2 = run([str(py), "-m", "alembic", "current"], backend)
    checks.append(Check("Estado Alembic", ok2, out2[-1500:]))
    return checks

if __name__ == "__main__":
    for c in verify(project_root()): print(("[OK] " if c.ok else "[ERROR] ") + c.name + " - " + c.detail)
