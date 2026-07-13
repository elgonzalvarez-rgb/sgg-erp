from fastapi import HTTPException


class ERPException(HTTPException):

    def __init__(

        self,

        status_code: int,

        detail: str,

    ):

        super().__init__(

            status_code=status_code,

            detail=detail,

        )


class NotFoundException(ERPException):

    def __init__(

        self,

        entity: str,

    ):

        super().__init__(

            404,

            f"{entity} no encontrado.",

        )


class BadRequestException(ERPException):

    def __init__(

        self,

        detail: str,

    ):

        super().__init__(

            400,

            detail,

        )


class UnauthorizedException(ERPException):

    def __init__(self):

        super().__init__(

            401,

            "No autorizado.",

        )