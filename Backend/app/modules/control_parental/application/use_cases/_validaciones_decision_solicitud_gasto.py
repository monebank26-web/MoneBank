from app.modules.control_parental.application.use_cases._validaciones_solicitud_gasto import (
    validar_padre_vinculado,
)
from app.shared.exceptions.control_parental_errors import (
    SolicitudGastoNoAutorizada,
    SolicitudGastoNoEncontrada,
    SolicitudGastoNoPendiente,
)


def validar_solicitud_decidible(unit_of_work, id_solicitud, id_padre):
    solicitud = unit_of_work.solicitudes_gasto.obtener_por_id(id_solicitud)
    if not solicitud:
        raise SolicitudGastoNoEncontrada()

    vinculo = validar_padre_vinculado(
        unit_of_work,
        id_padre,
        solicitud.id_usuario_dependiente,
    )
    if (
        solicitud.id_usuario_parental != id_padre
        or solicitud.id_control != vinculo.id_control
    ):
        raise SolicitudGastoNoAutorizada()

    if not solicitud.esta_pendiente():
        raise SolicitudGastoNoPendiente()

    return solicitud
