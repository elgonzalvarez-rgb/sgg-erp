from __future__ import annotations
import argparse
from common import Check, project_root, write_report
from verify_integrity import verify as integrity
from verify_backend import verify as backend
from verify_database import verify as database
from verify_frontend import verify as frontend

def main() -> int:
    p=argparse.ArgumentParser(); p.add_argument("project_root", nargs="?"); p.add_argument("--skip-build", action="store_true")
    a=p.parse_args(); root=project_root(a.project_root)
    checks: list[Check]=[]
    checks += integrity(root)
    checks += backend(root)
    checks += database(root)
    if not a.skip_build: checks += frontend(root)
    width=34
    print("\n"+"="*70); print("SGG ERP HEALTH CHECK — 7.4.1 SP1"); print("="*70)
    for c in checks:
        state="OK" if c.ok else "ERROR"
        print(f"{c.name:.<{width}} {state}")
        if not c.ok and c.detail: print("   "+c.detail.replace("\n","\n   "))
    ok=all(c.ok for c in checks)
    report=write_report(root, checks)
    print("-"*70); print("Estado general:" , "APROBADO" if ok else "REQUIERE ATENCIÓN")
    print("Reporte:", report); print("="*70)
    return 0 if ok else 1
if __name__=="__main__": raise SystemExit(main())
