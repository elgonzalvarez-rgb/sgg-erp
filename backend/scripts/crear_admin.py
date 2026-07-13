import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlalchemy import func, select  # noqa: E402

from app.core.security import hash_password  # noqa: E402
from app.database.database import SessionLocal  # noqa: E402
from app.models.usuario import Usuario  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Crear o actualizar administrador de SGG")
    parser.add_argument("--nombre", default="Administrador SGG")
    parser.add_argument("--correo", required=True)
    parser.add_argument("--password", required=True)
    args = parser.parse_args()

    if len(args.password) < 8:
        raise SystemExit("La contraseña debe tener al menos 8 caracteres.")

    with SessionLocal() as db:
        stmt = select(Usuario).where(func.lower(Usuario.correo) == args.correo.lower())
        usuario = db.scalar(stmt)
        if usuario is None:
            usuario = Usuario(
                nombre=args.nombre,
                correo=args.correo.lower(),
                password=hash_password(args.password),
                rol="Administrador",
                activo=True,
            )
            db.add(usuario)
            accion = "creado"
        else:
            usuario.nombre = args.nombre
            usuario.password = hash_password(args.password)
            usuario.rol = "Administrador"
            usuario.activo = True
            accion = "actualizado"

        db.commit()
        print(f"Administrador {accion}: {usuario.correo}")


if __name__ == "__main__":
    main()
