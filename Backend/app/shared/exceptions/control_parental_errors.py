from app.shared.exceptions.base import BusinessError


class ControlParentalException(BusinessError):
    message = "Error en control parental"


class UsuarioParentalNoEncontrado(ControlParentalException):
    message = "No se encontró el usuario indicado"


class VinculacionNoEncontrada(ControlParentalException):
    message = "No existe una vinculación parental activa"


class VinculacionDuplicada(ControlParentalException):
    message = "Las cuentas ya están vinculadas"


class VinculacionNoAutorizada(ControlParentalException):
    message = "Solo las cuentas autorizadas pueden realizar esta acción"


class CodigoInvalido(ControlParentalException):
    message = "El código es inválido o expiró"


class CodigoIntentosAgotados(ControlParentalException):
    message = "Se agotaron los intentos para este código"


class AutoVinculacionNoPermitida(ControlParentalException):
    message = "No puedes vincular una cuenta consigo misma"


class CorreoPadreNoCoincide(ControlParentalException):
    message = "El correo no corresponde al padre vinculado"


class LimiteParentalInvalido(ControlParentalException):
    message = "La configuración de límites parentales no es válida"


class LimiteParentalNoEncontrado(ControlParentalException):
    message = "No existe configuración de límites para la relación parental"


class GastoBloqueadoPorControlParental(ControlParentalException):
    message = "El gasto está bloqueado por la configuración de control parental"


class SolicitudGastoNoEncontrada(ControlParentalException):
    message = "No se encontró la solicitud de gasto"


class SolicitudGastoNoAutorizada(ControlParentalException):
    message = "No tienes autorización sobre esta solicitud de gasto"


class SolicitudGastoInvalida(ControlParentalException):
    message = "La solicitud de gasto no es válida"


class SolicitudGastoNoPendiente(ControlParentalException):
    message = "La solicitud de gasto ya fue decidida"
