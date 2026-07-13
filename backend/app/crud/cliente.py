from sqlalchemy.orm import Session

from app.crud.base_crud import BaseCRUD
from app.models.cliente import Cliente


class ClienteCRUD(BaseCRUD[Cliente]):

    model = Cliente

    def __init__(self, db: Session):
        super().__init__(db, Cliente)