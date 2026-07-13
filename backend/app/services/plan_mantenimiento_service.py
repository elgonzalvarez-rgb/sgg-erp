from sqlalchemy.orm import Session

from app.crud.plan_mantenimiento import PlanMantenimientoCRUD
from app.services.base_service import BaseService


class PlanMantenimientoService(BaseService):

    def __init__(
        self,
        db: Session,
    ):

        super().__init__(
            PlanMantenimientoCRUD(db)
        )

    def obtener_por_vehiculo(
        self,
        vehiculo_id: int,
    ):

        return self.crud.obtener_por_vehiculo(
            vehiculo_id
        )