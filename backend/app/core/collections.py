from __future__ import annotations

from collections.abc import Iterable
from typing import TypeVar


T = TypeVar("T")


def as_list(
    value: Iterable[T] | None,
) -> list[T]:
    """Normaliza resultados opcionales a una lista."""
    return list(value) if value is not None else []
