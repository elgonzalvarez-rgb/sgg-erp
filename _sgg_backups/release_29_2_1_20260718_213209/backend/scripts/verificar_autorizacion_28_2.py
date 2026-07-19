from pathlib import Path
import re, sys
ROOT=Path(__file__).resolve().parents[1]
checks={
 "OT protegidas": (ROOT/"app/modules/work_orders/api.py",r"require_permissions\(\"work_orders"),
 "Fotos protegidas": (ROOT/"app/modules/receptions/api.py",r"_ensure_photo_access"),
 "Usuarios protegidos": (ROOT/"app/modules/users/api.py",r"require_permissions|require_permission"),
 "Revocación por sesión": (ROOT/"app/dependencies/auth.py",r"SessionService\(db\)\.active"),
}
failed=[]
for name,(path,pattern) in checks.items():
    if not path.exists() or not re.search(pattern,path.read_text("utf-8")): failed.append(name)
if failed: print("AUTORIZACION 28.2: FALLA - "+", ".join(failed)); sys.exit(1)
print("AUTORIZACION 28.2: OK - controles críticos presentes.")
