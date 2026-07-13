from sqlalchemy.orm import Session

from app.crud.usuario import UsuarioCRUD
from app.models.usuario import Usuario
from app.schemas.usuario import UsuarioCreate, UsuarioUpdate
from app.services.base_service import BaseService


class UsuarioService(BaseService):

    def __init__(self, db: Session):
        super().__init__(UsuarioCRUD(db))

    # =====================================
    # LISTAR
    # =====================================

    def listar(self):
        return self.crud.get_all()

    # =====================================
    # OBTENER
    # =====================================

    def obtener(self, usuario_id: int):
        return self.crud.get(usuario_id)

    # =====================================
    # CREAR
    # =====================================

    def crear(self, datos: UsuarioCreate):

        usuario = Usuario(
            **datos.model_dump()
        )

        return self.crud.create(usuario)

    # =====================================
    # ACTUALIZAR
    # =====================================

    def actualizar(
        self,
        usuario_id: int,
        datos: UsuarioUpdate,
    ):

        usuario = self.crud.get(usuario_id)

        if usuario is None:
            raise ValueError("Usuario no encontrado.")

        for campo, valor in datos.model_dump(exclude_unset=True).items():
            setattr(usuario, campo, valor)

        self.crud.update()

        self.crud.refresh(usuario)

        return usuario

    # =====================================
    # ELIMINAR
    # =====================================

    def eliminar(self, usuario_id: int):

        usuario = self.crud.get(usuario_id)

        if usuario is None:
            raise ValueError("Usuario no encontrado.")

        self.crud.delete(usuario)

        return True