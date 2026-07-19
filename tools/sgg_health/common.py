from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import json, os, subprocess, sys

@dataclass
class Check:
    name: str
    ok: bool
    detail: str = ""


def project_root(value: str | None = None) -> Path:
    if value:
        return Path(value).expanduser().resolve()
    env = os.getenv("SGG_PROJECT_ROOT")
    if env:
        return Path(env).expanduser().resolve()
    here = Path(__file__).resolve()
    # project/tools/sgg_health/common.py
    return here.parents[2]


def python_exe(root: Path) -> Path:
    candidates = [
        root / "backend" / "venv" / "Scripts" / "python.exe",
        root / "backend" / ".venv" / "Scripts" / "python.exe",
    ]
    for item in candidates:
        if item.exists():
            return item
    return Path(sys.executable)


def run(cmd: list[str], cwd: Path, timeout: int = 180) -> tuple[bool, str]:
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False)
        text = (p.stdout or "") + (p.stderr or "")
        return p.returncode == 0, text.strip()
    except Exception as exc:
        return False, str(exc)


def write_report(root: Path, checks: list[Check], filename: str = "health_check_report.json") -> Path:
    report_dir = root / "diagnostics"
    report_dir.mkdir(parents=True, exist_ok=True)
    path = report_dir / filename
    path.write_text(json.dumps({
        "checks": [c.__dict__ for c in checks],
        "ok": all(c.ok for c in checks),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    return path
