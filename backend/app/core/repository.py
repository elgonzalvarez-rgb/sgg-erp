from __future__ import annotations

from typing import Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException


ModelT = TypeVar("ModelT")


class BaseRepository(Generic[ModelT]):
    """Operaciones de persistencia reutilizables.

    Esta clase no reemplaza la lógica de dominio. Evita repetir
    búsquedas por ID, listados básicos, persistencia y eliminación.
    """

    def __init__(
        self,
        db: Session,
        model: type[ModelT],
        entity_name: str | None = None,
    ):
        self.db = db
        self.model = model
        self.entity_name = (
            entity_name or model.__name__
        )

    def get(self, entity_id: int) -> ModelT | None:
        return self.db.get(
            self.model,
            entity_id,
        )

    def get_or_404(
        self,
        entity_id: int,
    ) -> ModelT:
        entity = self.get(entity_id)

        if entity is None:
            raise NotFoundException(
                self.entity_name,
                entity_id,
            )

        return entity

    def list_all(self) -> list[ModelT]:
        return list(
            self.db.scalars(
                select(self.model)
            ).all()
        )

    def add(
        self,
        entity: ModelT,
        *,
        commit: bool = True,
        refresh: bool = True,
    ) -> ModelT:
        self.db.add(entity)

        if commit:
            self.db.commit()

        if refresh:
            self.db.refresh(entity)

        return entity

    def delete(
        self,
        entity: ModelT,
        *,
        commit: bool = True,
    ) -> None:
        self.db.delete(entity)

        if commit:
            self.db.commit()

    def commit(self) -> None:
        self.db.commit()

    def flush(self) -> None:
        self.db.flush()
