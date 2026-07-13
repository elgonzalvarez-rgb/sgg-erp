from sqlalchemy import select
from sqlalchemy.orm import Session

from app.crud.base_crud import BaseCRUD
from app.models.notification import Notification


class NotificationCRUD(BaseCRUD[Notification]):

    model = Notification

    def __init__(self, db: Session):
        super().__init__(db, Notification)

    def pendientes(self):

        stmt = (
            select(self.model)
            .where(self.model.enviada == False)
        )

        return self.db.execute(stmt).scalars().all()