from typing import Generic, TypeVar

CrudType = TypeVar("CrudType")


class BaseService(Generic[CrudType]):

    def __init__(self, crud: CrudType):
        self.crud = crud

    # =====================================
    # CONSULTAS
    # =====================================

    def listar(self):
        return self.crud.get_all()

    def obtener(self, id: int):
        return self.crud.get(id)

    def existe(self, id: int):
        return self.crud.exists(id)

    def contar(self):
        return self.crud.count()

    # =====================================
    # CRUD
    # =====================================

    def crear(self, obj):
        return self.crud.create(obj)

    def actualizar(self, id: int, datos: dict):

        obj = self.crud.get(id)

        if obj is None:
            raise ValueError("Registro no encontrado")

        for campo, valor in datos.items():

            if valor is not None:
                setattr(obj, campo, valor)

        self.crud.update()

        return self.crud.refresh(obj)

    def eliminar(self, id: int):

        obj = self.crud.delete_by_id(id)

        if obj is None:
            raise ValueError("Registro no encontrado")

        return obj