from sqlalchemy.orm import Session

from app.crud.cliente import ClienteCRUD

from app.schemas.cliente import (
    ClienteCreate,
    ClienteUpdate,
)

from app.services.base_service import BaseService


class ClienteService(BaseService[ClienteCRUD]):

    def __init__(self, db: Session):
        super().__init__(ClienteCRUD(db))

    def crear(
        self,
        datos: ClienteCreate,
    ):

        cliente = self.crud.model(
            **datos.model_dump()
        )

        return self.create(cliente)

    def actualizar(
        self,
        cliente_id: int,
        datos: ClienteUpdate,
    ):

        cliente = self.obtener(cliente_id)

        if cliente is None:
            raise ValueError(
                "Cliente no encontrado."
            )

        for campo, valor in datos.model_dump(
            exclude_unset=True
        ).items():

            setattr(
                cliente,
                campo,
                valor,
            )

        self.crud.update()

        return cliente