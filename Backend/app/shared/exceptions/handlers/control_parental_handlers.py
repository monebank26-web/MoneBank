from fastapi import FastAPI

from app.shared.exceptions.control_parental_errors import (
    AutoVinculacionNoPermitida,
    CodigoIntentosAgotados,
    CodigoInvalido,
    CorreoPadreNoCoincide,
    GastoBloqueadoPorControlParental,
    LimiteParentalInvalido,
    LimiteParentalNoEncontrado,
    SolicitudGastoInvalida,
    SolicitudGastoNoAutorizada,
    SolicitudGastoNoEncontrada,
    SolicitudGastoNoPendiente,
    UsuarioParentalNoEncontrado,
    VinculacionDuplicada,
    VinculacionNoAutorizada,
    VinculacionNoEncontrada,
)
from app.shared.exceptions.handlers._helpers import registrar_error_business


def register_control_parental_exception_handlers(app: FastAPI):
    registrar_error_business(app, UsuarioParentalNoEncontrado, 404)
    registrar_error_business(app, VinculacionNoEncontrada, 404)
    registrar_error_business(app, VinculacionDuplicada, 409)
    registrar_error_business(app, VinculacionNoAutorizada, 403)
    registrar_error_business(app, CodigoInvalido, 400)
    registrar_error_business(app, CodigoIntentosAgotados, 429)
    registrar_error_business(app, AutoVinculacionNoPermitida, 400)
    registrar_error_business(app, CorreoPadreNoCoincide, 400)
    registrar_error_business(app, LimiteParentalInvalido, 400)
    registrar_error_business(app, LimiteParentalNoEncontrado, 404)
    registrar_error_business(app, GastoBloqueadoPorControlParental, 403)
    registrar_error_business(app, SolicitudGastoInvalida, 400)
    registrar_error_business(app, SolicitudGastoNoAutorizada, 403)
    registrar_error_business(app, SolicitudGastoNoEncontrada, 404)
    registrar_error_business(app, SolicitudGastoNoPendiente, 409)
