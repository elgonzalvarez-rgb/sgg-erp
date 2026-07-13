from typing import Generic, TypeVar, Type

from sqlalchemy import select
from sqlalchemy.orm import Session

ModelType = TypeVar("ModelType")


class BaseCRUD(Generic[ModelType]):

    def __init__(
        self,
        db: Session,
        model: Type[ModelType],
    ):
        self.db = db
        self.model = model

    # =====================================
    # CONSULTAS
    # =====================================

    def get(self, id: int):

        stmt = select(self.model).where(self.model.id == id)

        return self.db.execute(stmt).scalar_one_or_none()

    def get_all(self):

        stmt = select(self.model)

        return self.db.execute(stmt).scalars().all()

    def exists(self, id: int):

        return self.get(id) is not None

    def count(self):

        return len(self.get_all())

    # =====================================
    # CRUD
    # =====================================

    def create(self, obj):

        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)

        return obj

    def update(self):

        self.db.commit()

    def refresh(self, obj):

        self.db.refresh(obj)

        return obj

    def delete(self, obj):

        self.db.delete(obj)
        self.db.commit()

    def delete_by_id(self, id: int):

        obj = self.get(id)

        if obj is not None:
            self.delete(obj)

        return obj