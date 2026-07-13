from sqlalchemy import select
from sqlalchemy.orm import Session

from app.crud.base_crud import BaseCRUD
from app.models.vehiculo import Vehiculo


class VehiculoCRUD(BaseCRUD[Vehiculo]):

    model = Vehiculo

    def __init__(self, db: Session):
        super().__init__(db, Vehiculo)

    def obtener_por_cliente(
        self,
        cliente_id: int,
    ):

        stmt = (
            select(self.model)
            .where(self.model.cliente_id == cliente_id)
        )

        return self.db.execute(stmt).scalars().all()

    def obtener_por_patente(
        self,
        patente: str,
    ):

        stmt = (
            select(self.model)
            .where(self.model.patente == patente)
        )

        return self.db.execute(stmt).scalar_one_or_none()