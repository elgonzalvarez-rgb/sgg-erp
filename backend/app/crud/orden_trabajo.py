from sqlalchemy import select
from sqlalchemy.orm import Session

from app.crud.base_crud import BaseCRUD
from app.models.orden_trabajo import OrdenTrabajo


class OrdenTrabajoCRUD(BaseCRUD[OrdenTrabajo]):

    def __init__(self, db: Session):
        super().__init__(db, OrdenTrabajo)

    def obtener_por_cliente(
        self,
        cliente_id: int,
    ):

        stmt = (
            select(self.model)
            .where(self.model.cliente_id == cliente_id)
        )

        return self.db.execute(stmt).scalars().all()

    def obtener_por_vehiculo(
        self,
        vehiculo_id: int,
    ):

        stmt = (
            select(self.model)
            .where(self.model.vehiculo_id == vehiculo_id)
        )

        return self.db.execute(stmt).scalars().all()

    def obtener_por_estado(
        self,
        estado: str,
    ):

        stmt = (
            select(self.model)
            .where(self.model.estado == estado)
        )

        return self.db.execute(stmt).scalars().all()

    def obtener_abiertas(self):

        stmt = (
            select(self.model)
            .where(self.model.estado != "FINALIZADA")
        )

        return self.db.execute(stmt).scalars().all()