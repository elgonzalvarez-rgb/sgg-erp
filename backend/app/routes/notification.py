from sqlalchemy.orm import Session

from app.crud.base_crud import BaseCRUD
from app.models.notification import Notification


class NotificationCRUD(BaseCRUD[Notification]):

    model = Notification

    def __init__(self, db: Session):
        super().__init__(db, Notification)

    def obtener_no_leidas(self):

        return (
            self.db.query(self.model)
            .filter(self.model.leida == False)
            .all()
        )