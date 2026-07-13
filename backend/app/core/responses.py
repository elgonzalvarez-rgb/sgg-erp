from fastapi.responses import JSONResponse


class ApiResponse:

    @staticmethod
    def success(

        data=None,

        message="OK",

    ):

        return JSONResponse(

            status_code=200,

            content={

                "success": True,

                "message": message,

                "data": data,

            },

        )

    @staticmethod
    def created(

        data=None,

        message="Creado correctamente",

    ):

        return JSONResponse(

            status_code=201,

            content={

                "success": True,

                "message": message,

                "data": data,

            },

        )

    @staticmethod
    def deleted(

        message="Eliminado correctamente",

    ):

        return JSONResponse(

            status_code=200,

            content={

                "success": True,

                "message": message,

            },

        )