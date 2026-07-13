from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Optional, List

T = TypeVar("T")


class IRepository(ABC, Generic[T]):

    @abstractmethod
    def get(self, entity_id: int) -> Optional[T]:
        ...

    @abstractmethod
    def get_all(self) -> List[T]:
        ...

    @abstractmethod
    def create(self, obj):
        ...

    @abstractmethod
    def update(self, entity_id: int, obj):
        ...

    @abstractmethod
    def delete(self, entity_id: int):
        ...