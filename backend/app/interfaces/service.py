from abc import ABC, abstractmethod


class IService(ABC):

    @abstractmethod
    def create(self, data):
        ...

    @abstractmethod
    def update(self, entity_id: int, data):
        ...

    @abstractmethod
    def delete(self, entity_id: int):
        ...