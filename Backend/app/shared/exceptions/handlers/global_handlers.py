from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.shared.responses import ErrorResponse


def register_global_exception_handlers(app: FastAPI):

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        detalles = [
            {
                "campo": ".".join(str(parte) for parte in error["loc"][1:]),
                "mensaje": error["msg"],
            }
            for error in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content=ErrorResponse(
                message="Datos de entrada inválidos",
                details=detalles,
            ).model_dump(exclude_none=True)
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content=ErrorResponse(message="Error interno del servidor").model_dump(exclude_none=True)
        )