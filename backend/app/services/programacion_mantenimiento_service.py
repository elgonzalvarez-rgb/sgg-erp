from sqlalchemy.orm import Session

from app.crud.programacion_mantenimiento import (
    ProgramacionMantenimientoCRUD,
)

from app.services.base_service import BaseService


class ProgramacionMantenimientoService(BaseService):

    def __init__(
        self,
        db: Session,
    ):

        super().__init__(
            ProgramacionMantenimientoCRUD(db)
        )

    def obtener_por_vehiculo(
        self,
        vehiculo_id: int,
    ):

        return self.crud.obtener_por_vehiculo(
            vehiculo_id
        )