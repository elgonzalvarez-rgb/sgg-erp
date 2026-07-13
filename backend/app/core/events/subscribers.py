from abc import ABC, abstractmethod


class EventSubscriber(ABC):

    @abstractmethod
    def listen(self):
        """
        Lista de eventos que escucha.
        """
        pass

    @abstractmethod
    def handle(self, event):
        """
        Ejecuta la acción.
        """
        pass