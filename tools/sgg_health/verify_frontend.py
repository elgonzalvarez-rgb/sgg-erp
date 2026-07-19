from __future__ import annotations
from pathlib import Path
from common import Check, project_root, run

def verify(root: Path) -> list[Check]:
    frontend = root / "frontend-react"
    npm = "npm.cmd" if __import__('os').name == 'nt' else "npm"
    ok, out = run([npm, "run", "build"], frontend, timeout=300)
    return [Check("Frontend compila", ok, "npm run build OK" if ok else out[-1800:])]

if __name__ == "__main__":
    for c in verify(project_root()): print(("[OK] " if c.ok else "[ERROR] ") + c.name + " - " + c.detail)
