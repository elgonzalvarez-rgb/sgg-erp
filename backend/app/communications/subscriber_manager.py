from app.core.events.event import (
    Event,
    OrdenTrabajoCreadaEvent,
    OrdenTrabajoEstadoEvent,
)

from app.core.events.subscribers import EventSubscriber


class EmailSubscriber(EventSubscriber):

    def listen(self):
        """
        Eventos que este subscriber escucha.
        """
        return (
            OrdenTrabajoCreadaEvent,
            OrdenTrabajoEstadoEvent,
        )

    def handle(self, event: Event):

        print()
        print("===================================")
        print("EMAIL SUBSCRIBER")
        print(type(event).__name__)
        print(event)
        print("===================================")
        print()