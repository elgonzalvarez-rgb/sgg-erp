from sqlalchemy import select
from app.database.database import SessionLocal
from app.models.usuario import Usuario

INVALID={"string","test","demo","admin demo"}
with SessionLocal() as db:
    users=db.scalars(select(Usuario)).all()
    changed=[]
    for u in users:
        if (u.nombre or "").strip().lower() in INVALID:
            u.activo=False
            changed.append(u.nombre)
    db.commit()
    print("Usuarios de prueba desactivados:", changed or "ninguno")
