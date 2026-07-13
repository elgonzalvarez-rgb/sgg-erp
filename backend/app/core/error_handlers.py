import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions import AppException

logger = logging.getLogger("sgg.errors")


def build_error_response(
    *,
    status_code: int,
    code: str,
    message: str,
    path: str,
    details: Any | None = None,
) -> JSONResponse:
    error: dict[str, Any] = {
        "code": code,
        "message": message,
        "path": path,
    }

    if details is not None:
        error["details"] = details

    return JSONResponse(
        status_code=status_code,
        content={
            "success": False,
            "error": error,
        },
    )


async def app_exception_handler(
    request: Request,
    exc: AppException,
) -> JSONResponse:
    logger.warning(
        "Error controlado | code=%s | path=%s | message=%s",
        exc.code,
        request.url.path,
        exc.message,
    )

    return build_error_response(
        status_code=exc.status_code,
        code=exc.code,
        message=exc.message,
        path=request.url.path,
        details=exc.details,
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    errors: list[dict[str, Any]] = []

    for error in exc.errors():
        errors.append(
            {
                "field": ".".join(
                    str(item) for item in error.get("loc", [])
                ),
                "message": error.get("msg"),
                "type": error.get("type"),
            }
        )

    return build_error_response(
        status_code=422,
        code="validation_error",
        message="Los datos enviados no son válidos.",
        path=request.url.path,
        details=errors,
    )


async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    if isinstance(exc.detail, str):
        message = exc.detail
    else:
        message = "La solicitud no pudo ser procesada."

    return build_error_response(
        status_code=exc.status_code,
        code="http_error",
        message=message,
        path=request.url.path,
    )


async def database_exception_handler(
    request: Request,
    exc: SQLAlchemyError,
) -> JSONResponse:
    logger.exception(
        "Error de base de datos | path=%s",
        request.url.path,
    )

    return build_error_response(
        status_code=503,
        code="database_error",
        message="No fue posible completar la operación en la base de datos.",
        path=request.url.path,
    )


async def unexpected_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    logger.exception(
        "Error no controlado | path=%s",
        request.url.path,
    )

    return build_error_response(
        status_code=500,
        code="internal_server_error",
        message="Ocurrió un error interno inesperado.",
        path=request.url.path,
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(
        AppException,
        app_exception_handler,
    )

    app.add_exception_handler(
        RequestValidationError,
        validation_exception_handler,
    )

    app.add_exception_handler(
        StarletteHTTPException,
        http_exception_handler,
    )

    app.add_exception_handler(
        SQLAlchemyError,
        database_exception_handler,
    )

    app.add_exception_handler(
        Exception,
        unexpected_exception_handler,
    )