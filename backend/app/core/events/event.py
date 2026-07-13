from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class Event:
    """
    Evento base del sistema.
    """

    timestamp: datetime = datetime.utcnow()


@dataclass
class OrdenTrabajoCreadaEvent(Event):
    orden: Any = None


@dataclass
class OrdenTrabajoEstadoEvent(Event):
    orden: Any = None
    estado: str = ""