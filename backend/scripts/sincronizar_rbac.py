import sys
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import selectinload

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.database.database import SessionLocal
from app.models.usuario import Usuario
from app.modules.security.catalog import (
    PERMISSIONS,
    ROLES,
    ROLE_PERMISSION_CODES,
)
from app.modules.security.models import Permission, Role


ADMIN_EMAIL = "admin@mantenimientosgg.cl"


def sincronizar_roles(db) -> dict[str, Role]:
    roles_by_code: dict[str, Role] = {}

    for definition in ROLES:
        role = db.scalar(
            select(Role).where(Role.code == definition.code)
        )

        if role is None:
            role = Role(
                code=definition.code,
                name=definition.name,
                description=definition.description,
                is_system=True,
                active=True,
            )
            db.add(role)
            db.flush()
        else:
            role.name = definition.name
            role.description = definition.description
            role.is_system = True
            role.active = True

        roles_by_code[definition.code] = role

    db.flush()
    return roles_by_code


def sincronizar_permisos(db) -> dict[str, Permission]:
    permissions_by_code: dict[str, Permission] = {}

    for definition in PERMISSIONS:
        permission = db.scalar(
            select(Permission).where(
                Permission.code == definition.code
            )
        )

        if permission is None:
            permission = Permission(
                code=definition.code,
                name=definition.name,
                module=definition.module,
                description=definition.name,
            )
            db.add(permission)
            db.flush()
        else:
            permission.name = definition.name
            permission.module = definition.module
            permission.description = definition.name

        permissions_by_code[definition.code] = permission

    db.flush()
    return permissions_by_code


def asignar_permisos(
    roles_by_code: dict[str, Role],
    permissions_by_code: dict[str, Permission],
) -> None:
    for role_code, permission_codes in ROLE_PERMISSION_CODES.items():
        role = roles_by_code[role_code]

        role.permissions = [
            permissions_by_code[permission_code]
            for permission_code in sorted(permission_codes)
            if permission_code in permissions_by_code
        ]


def asegurar_administrador(
    db,
    roles_by_code: dict[str, Role],
) -> Usuario:
    admin = db.scalar(
        select(Usuario)
        .options(
            selectinload(Usuario.role).selectinload(Role.permissions)
        )
        .where(Usuario.correo == ADMIN_EMAIL)
    )

    if admin is None:
        raise SystemExit(
            f"No existe el administrador {ADMIN_EMAIL}. "
            "Créalo primero con scripts\\crear_admin.py."
        )

    admin_role = roles_by_code["ADMIN"]

    admin.role_id = admin_role.id
    admin.rol = "Administrador"
    admin.activo = True

    db.flush()
    return admin


def main() -> None:
    with SessionLocal() as db:
        try:
            roles_by_code = sincronizar_roles(db)
            permissions_by_code = sincronizar_permisos(db)

            asignar_permisos(
                roles_by_code,
                permissions_by_code,
            )

            admin = asegurar_administrador(
                db,
                roles_by_code,
            )

            db.commit()

            admin_role = db.scalar(
                select(Role)
                .options(selectinload(Role.permissions))
                .where(Role.code == "ADMIN")
            )

            permission_codes = sorted(
                permission.code
                for permission in admin_role.permissions
            )

            print("========================================")
            print("SGG ERP - SINCRONIZACION RBAC")
            print("========================================")
            print(f"Roles sincronizados: {len(roles_by_code)}")
            print(
                f"Permisos sincronizados: "
                f"{len(permissions_by_code)}"
            )
            print(
                f"Permisos del Administrador: "
                f"{len(permission_codes)}"
            )
            print(f"Administrador: {admin.correo}")
            print(f"Rol: {admin_role.code}")
            print("")
            print("Permisos críticos confirmados:")

            critical_permissions = (
                "roles.view",
                "users.view",
                "users.create",
                "users.update",
                "users.deactivate",
            )

            for code in critical_permissions:
                status = "OK" if code in permission_codes else "FALTA"
                print(f"  [{status}] {code}")

            print("")
            print("Sincronización RBAC completada.")

        except Exception:
            db.rollback()
            raise


if __name__ == "__main__":
    main()