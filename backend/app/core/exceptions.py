from typing import Any


class AppException(Exception):
    """Excepción base controlada de SGG ERP."""

    status_code: int = 400
    code: str = "application_error"
    message: str = "Ocurrió un error en la aplicación."

    def __init__(
        self,
        message: str | None = None,
        *,
        details: Any | None = None,
    ) -> None:
        self.message = message or self.message
        self.details = details
        super().__init__(self.message)


class NotFoundException(AppException):
    status_code = 404
    code = "not_found"

    def __init__(
        self,
        entity: str,
        identifier: Any | None = None,
    ) -> None:
        message = f"{entity} no encontrado."

        if identifier is not None:
            message = f"{entity} con identificador '{identifier}' no encontrado."

        super().__init__(message)


class BadRequestException(AppException):
    status_code = 400
    code = "bad_request"


class UnauthorizedException(AppException):
    status_code = 401
    code = "unauthorized"
    message = "Credenciales inválidas o sesión expirada."


class ForbiddenException(AppException):
    status_code = 403
    code = "forbidden"
    message = "No tienes permisos para realizar esta acción."


class ConflictException(AppException):
    status_code = 409
    code = "conflict"


class DatabaseException(AppException):
    status_code = 503
    code = "database_error"
    message = "No fue posible completar la operación en la base de datos."