from sqlalchemy.orm import Session

from app.crud.base_crud import BaseCRUD

from app.models.programacion_mantenimiento import (
    ProgramacionMantenimiento,
)


class ProgramacionMantenimientoCRUD(BaseCRUD):

    def __init__(self, db: Session):

        super().__init__(
            db=db,
            model=ProgramacionMantenimiento,
        )

    def obtener_por_vehiculo(
        self,
        vehiculo_id: int,
    ):

        return (
            self.db.query(self.model)
            .filter(
                self.model.vehiculo_id == vehiculo_id
            )
            .all()
        )