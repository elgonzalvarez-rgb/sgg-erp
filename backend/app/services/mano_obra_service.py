from sqlalchemy.orm import Session

from app.crud.mano_obra_ot import ManoObraOTCRUD

from app.schemas.mano_obra_ot import (
    ManoObraOTCreate,
    ManoObraOTUpdate,
)

from app.services.base_service import BaseService


class ManoObraOTService(BaseService[ManoObraOTCRUD]):

    def __init__(self, db: Session):
        super().__init__(ManoObraOTCRUD(db))

    def crear(
        self,
        datos: ManoObraOTCreate,
    ):

        mano = self.crud.model(
            **datos.model_dump()
        )

        return self.create(mano)

    def actualizar(
        self,
        mano_id: int,
        datos: ManoObraOTUpdate,
    ):

        mano = self.obtener(mano_id)

        if mano is None:
            raise ValueError("Registro no encontrado.")

        for campo, valor in datos.model_dump(
            exclude_unset=True
        ).items():

            setattr(
                mano,
                campo,
                valor,
            )

        self.crud.update()

        return mano