from app.core.events.subscribers import EventSubscriber

from app.core.events.event import (
    Event,
    OrdenTrabajoCreadaEvent,
    OrdenTrabajoEstadoEvent,
)


class EmailSubscriber(EventSubscriber):

    def listen(self):
        return [
            OrdenTrabajoCreadaEvent,
            OrdenTrabajoEstadoEvent,
        ]

    def handle(self, event):

        print(
            f"[EMAIL] Evento recibido: {event.__class__.__name__}"
        )