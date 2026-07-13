import argparse
import sys
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import selectinload

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.database.database import SessionLocal
from app.models.usuario import Usuario
from app.modules.security.models import Role


CANONICAL_ROLES = {
    "ADMIN": {
        "name": "Administrador",
        "aliases": {
            "ADMINISTRADOR",
            "ADMIN",
        },
    },
    "SUPERVISOR": {
        "name": "Supervisor",
        "aliases": {
            "SUPERVISOR",
        },
    },
    "MECHANIC": {
        "name": "Mecánico",
        "aliases": {
            "MECHANIC",
            "MECANICO",
            "MECÁNICO",
        },
    },
    "WAREHOUSE": {
        "name": "Bodega",
        "aliases": {
            "WAREHOUSE",
            "BODEGA",
        },
    },
    "CLIENT": {
        "name": "Cliente",
        "aliases": {
            "CLIENT",
            "CLIENTE",
        },
    },
}


def normalize(value: str | None) -> str:
    return (value or "").strip().upper()


def role_matches_alias(role: Role, aliases: set[str]) -> bool:
    return (
        normalize(role.code) in aliases
        or normalize(role.name) in aliases
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Detectar y consolidar roles duplicados de SGG ERP."
    )

    parser.add_argument(
        "--apply",
        action="store_true",
        help="Aplica los cambios. Sin este parámetro solo muestra una simulación.",
    )

    args = parser.parse_args()

    with SessionLocal() as db:
        roles = list(
            db.scalars(
                select(Role)
                .options(selectinload(Role.permissions))
                .order_by(Role.id)
            ).unique()
        )

        users = list(
            db.scalars(
                select(Usuario).order_by(Usuario.id)
            )
        )

        roles_by_code = {
            normalize(role.code): role
            for role in roles
        }

        changes: list[str] = []

        for canonical_code, definition in CANONICAL_ROLES.items():
            canonical = roles_by_code.get(canonical_code)

            if canonical is None:
                changes.append(
                    f"[ERROR] No existe el rol canónico {canonical_code}."
                )
                continue

            canonical.name = definition["name"]
            canonical.active = True

            duplicate_roles = [
                role
                for role in roles
                if role.id != canonical.id
                and role_matches_alias(
                    role,
                    definition["aliases"],
                )
            ]

            for duplicate in duplicate_roles:
                affected_users = [
                    user
                    for user in users
                    if user.role_id == duplicate.id
                ]

                for user in affected_users:
                    changes.append(
                        f"[USUARIO] {user.correo}: "
                        f"{duplicate.code} -> {canonical.code}"
                    )

                    if args.apply:
                        user.role_id = canonical.id
                        user.rol = canonical.name

                canonical_permission_ids = {
                    permission.id
                    for permission in canonical.permissions
                }

                for permission in duplicate.permissions:
                    if permission.id not in canonical_permission_ids:
                        changes.append(
                            f"[PERMISO] {permission.code}: "
                            f"{duplicate.code} -> {canonical.code}"
                        )

                        if args.apply:
                            canonical.permissions.append(permission)
                            canonical_permission_ids.add(permission.id)

                changes.append(
                    f"[ELIMINAR ROL] id={duplicate.id}, "
                    f"code={duplicate.code}, name={duplicate.name}"
                )

                if args.apply:
                    duplicate.permissions.clear()
                    db.delete(duplicate)

        print("=" * 60)
        print("SGG ERP - DEPURACIÓN DE ROLES")
        print("=" * 60)

        if not changes:
            print("No se detectaron roles duplicados.")
        else:
            for change in changes:
                print(change)

        if args.apply:
            db.commit()
            print("")
            print("Cambios aplicados correctamente.")
        else:
            db.rollback()
            print("")
            print("SIMULACIÓN: no se modificó la base de datos.")
            print("Para aplicar los cambios ejecuta:")
            print("python scripts\\depurar_roles_duplicados.py --apply")


if __name__ == "__main__":
    main()