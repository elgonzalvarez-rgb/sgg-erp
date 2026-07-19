from __future__ import annotations

from contextlib import contextmanager
from typing import Generator, TypeVar

TSession = TypeVar("TSession")


@contextmanager
def transactional(session: TSession) -> Generator[TSession, None, None]:
    """Control transaccional compatible con Session de SQLAlchemy.

    Realiza commit al completar y rollback ante cualquier excepción.
    No crea una sesión nueva: el workflow conserva una única unidad de trabajo.
    """
    try:
        yield session
        session.commit()  # type: ignore[attr-defined]
    except Exception:
        session.rollback()  # type: ignore[attr-defined]
        raise
