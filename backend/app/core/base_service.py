from typing import Generic, TypeVar

ModelType = TypeVar("ModelType")
CreateSchemaType = TypeVar("CreateSchemaType")
UpdateSchemaType = TypeVar("UpdateSchemaType")


class BaseService(
    Generic[
        ModelType,
        CreateSchemaType,
        UpdateSchemaType,
    ]
):
    """
    Clase base para todos los servicios del ERP.

    Centraliza operaciones comunes.

    Los módulos sólo implementan
    sus reglas de negocio.
    """

    def __init__(self, crud):

        self.crud = crud

    # =====================================================
    # CONSULTAS
    # =====================================================

    def obtener(self, id_: int):

        return self.crud.get(id_)

    def listar(self):

        return self.crud.get_all()

    # =====================================================
    # ELIMINAR
    # =====================================================

    def eliminar(self, id_: int):

        objeto = self.crud.get(id_)

        if objeto is None:

            raise ValueError(
                "Registro no encontrado."
            )

        self.crud.delete(objeto)