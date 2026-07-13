from sqlalchemy.orm import Session

from app.models.auditoria import Auditoria

from app.services.base_service import BaseService


class AuditoriaService(BaseService):

    def __init__(self, db: Session):
        super().__init__(None)
        self.db = db

    def registrar(self, **kwargs):

        auditoria = Auditoria(**kwargs)

        self.db.add(auditoria)
        self.db.commit()
        self.db.refresh(auditoria)

        return auditoria