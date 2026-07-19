from __future__ import annotations

from collections import defaultdict, deque
from threading import Lock
from time import monotonic

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.config.settings import settings


class SecurityOperationsMiddleware(BaseHTTPMiddleware):
    """Cabeceras defensivas y límite básico de intentos de acceso."""

    def __init__(self, app):
        super().__init__(app)
        self._attempts: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    async def dispatch(self, request: Request, call_next):
        client = request.client.host if request.client else "unknown"
        attempts = None

        if request.method == "POST" and request.url.path == "/auth/login":
            now = monotonic()
            window = settings.LOGIN_RATE_LIMIT_WINDOW_SECONDS

            with self._lock:
                attempts = self._attempts[client]

                while attempts and now - attempts[0] > window:
                    attempts.popleft()

                if len(attempts) >= settings.LOGIN_RATE_LIMIT_ATTEMPTS:
                    return JSONResponse(
                        status_code=429,
                        content={
                            "detail": "Demasiados intentos. Espera cinco minutos."
                        },
                        headers={"Retry-After": str(window)},
                    )

        response = await call_next(request)

        if attempts is not None:
            with self._lock:
                if response.status_code == 401:
                    attempts.append(monotonic())
                elif response.status_code < 400:
                    attempts.clear()

        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Permissions-Policy"] = (
            "camera=(self), geolocation=(self), microphone=()"
        )
        response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
        response.headers["Cross-Origin-Resource-Policy"] = "same-origin"

        path = request.url.path

        if path.startswith(("/docs", "/redoc", "/openapi.json")):
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
                "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
                "img-src 'self' data: blob: https:; "
                "connect-src 'self'; "
                "font-src 'self' data: https://cdn.jsdelivr.net; "
                "object-src 'none'; "
                "base-uri 'self'; "
                "frame-ancestors 'none';"
            )
        else:
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; "
                "script-src 'self'; "
                "style-src 'self' 'unsafe-inline'; "
                "img-src 'self' data: blob:; "
                "connect-src 'self'; "
                "font-src 'self' data:; "
                "object-src 'none'; "
                "base-uri 'self'; "
                "frame-ancestors 'none';"
            )

        if request.url.scheme == "https":
            response.headers["Strict-Transport-Security"] = (
                "max-age=31536000; includeSubDomains"
            )

        if request.url.path.startswith("/auth"):
            response.headers["Cache-Control"] = "no-store"

        return response