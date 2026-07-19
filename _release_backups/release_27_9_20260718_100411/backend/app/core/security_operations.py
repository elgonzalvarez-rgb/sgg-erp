from __future__ import annotations

from collections import defaultdict, deque
from threading import Lock
from time import monotonic

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.config.settings import settings


class SecurityOperationsMiddleware(BaseHTTPMiddleware):
    """Cabeceras defensivas y límite básico de intentos de acceso para el piloto."""

    def __init__(self, app):
        super().__init__(app)
        self._attempts: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    async def dispatch(self, request: Request, call_next):
        if request.method == "POST" and request.url.path == "/auth/login":
            client = request.client.host if request.client else "unknown"
            now = monotonic()
            window = settings.LOGIN_RATE_LIMIT_WINDOW_SECONDS
            with self._lock:
                attempts = self._attempts[client]
                while attempts and now - attempts[0] > window:
                    attempts.popleft()
                if len(attempts) >= settings.LOGIN_RATE_LIMIT_ATTEMPTS:
                    return JSONResponse(
                        status_code=429,
                        content={"detail": "Demasiados intentos. Espera cinco minutos."},
                        headers={"Retry-After": str(window)},
                    )
                attempts.append(now)

        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(self), geolocation=(self), microphone=()"
        if request.url.path.startswith("/auth"):
            response.headers["Cache-Control"] = "no-store"
        return response
