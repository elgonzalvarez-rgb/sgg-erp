from __future__ import annotations

from contextvars import ContextVar
from uuid import uuid4

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

_correlation_id: ContextVar[str | None] = ContextVar("sgg_correlation_id", default=None)


def get_correlation_id() -> str:
    """Devuelve el identificador de trazabilidad de la petición actual."""
    return _correlation_id.get() or str(uuid4())


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """Propaga un X-Correlation-ID por toda la petición y su respuesta."""

    async def dispatch(self, request: Request, call_next):
        correlation_id = (
            request.headers.get("X-Correlation-ID")
            or request.headers.get("X-Request-ID")
            or str(uuid4())
        )
        token = _correlation_id.set(correlation_id)
        request.state.correlation_id = correlation_id
        try:
            response = await call_next(request)
            response.headers["X-Correlation-ID"] = correlation_id
            return response
        finally:
            _correlation_id.reset(token)
