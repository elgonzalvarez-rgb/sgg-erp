import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import func, inspect, select  # noqa: E402

from app.database.database import SessionLocal, engine  # noqa: E402
from app.models.usuario import Usuario  # noqa: E402
from app.modules.security.models import Permission, Role  # noqa: E402


def main() -> None:
    inspector = inspect(engine)
    expected_tables = {"roles", "permissions", "role_permissions", "usuarios"}
    missing = sorted(expected_tables - set(inspector.get_table_names()))
    if missing:
        raise SystemExit(f"Faltan tablas RBAC: {', '.join(missing)}")

    user_columns = {column["name"] for column in inspector.get_columns("usuarios")}
    if "role_id" not in user_columns:
        raise SystemExit("Falta usuarios.role_id. Ejecuta: alembic upgrade head")

    with SessionLocal() as db:
        role_count = db.scalar(select(func.count(Role.id))) or 0
        permission_count = db.scalar(select(func.count(Permission.id))) or 0
        users_without_role = db.scalar(
            select(func.count(Usuario.id)).where(Usuario.role_id.is_(None))
        ) or 0

    print("Verificación RBAC correcta")
    print(f"Roles: {role_count}")
    print(f"Permisos: {permission_count}")
    print(f"Usuarios sin rol: {users_without_role}")

    if role_count < 5 or permission_count < 25 or users_without_role:
        raise SystemExit("La configuración RBAC está incompleta.")


if __name__ == "__main__":
    main()
