import re, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
issues=[]
patterns=[
    (re.compile(r"SGG_ERP_SECRET_KEY_2026"),"Clave JWT histórica"),
    (re.compile(r"SECRET_KEY\s*=\s*['\"][^'\"]{8,}['\"]"),"Secreto escrito en código"),
    (re.compile(r"allow_origins\s*=\s*\[?['\"]\*"),"CORS abierto"),
]
for path in (ROOT/"app").rglob("*.py"):
    text=path.read_text("utf-8",errors="ignore")
    for pattern,label in patterns:
        if pattern.search(text): issues.append(f"{label}: {path.relative_to(ROOT)}")
required=[ROOT/"app/modules/security/session_service.py",ROOT/"app/core/security_operations.py",ROOT/"scripts/migrar_28_2.py"]
for path in required:
    if not path.exists(): issues.append(f"Falta control requerido: {path.relative_to(ROOT)}")
if issues:
    print("AUDITORIA 28.2: FALLA"); print("\n".join(f"- {x}" for x in issues)); sys.exit(1)
print("AUDITORIA 28.2: OK - secretos, sesiones y configuración estática verificados.")
