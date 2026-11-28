from app.core.security.roles import HIJO, TIPOS_PARENTALES
from app.modules.control_parental.application.use_cases._validaciones_solicitud_gasto import (
    validar_padre_vinculado,
    validar_usuario_padre,
)
from app.shared.exceptions.control_parental_errors import (
    SolicitudGastoNoAutorizada,
    SolicitudGastoNoEncontrada,
)


class ListarSolicitudesGastoPendientes:

    def __init__(self, unit_of_work):
        self.unit_of_work = unit_of_work

    def execute(self, id_padre, id_dependiente=None):
        if id_dependiente is None:
            validar_usuario_padre(self.unit_of_work, id_padre)
            return self.unit_of_work.solicitudes_gasto.listar_pendientes_por_padre(
                id_padre
            )

        vinculo = validar_padre_vinculado(
            self.unit_of_work,
            id_padre,
            id_dependiente,
        )
        solicitudes = (
            self.unit_of_work.solicitudes_gasto.listar_pendientes_por_dependiente(
                id_dependiente
            )
        )
        return [
            solicitud
            for solicitud in solicitudes
            if solicitud.id_control == vinculo.id_control
            and solicitud.id_usuario_parental == id_padre
        ]


class ObtenerSolicitudGasto:

    def __init__(self, unit_of_work):
        self.unit_of_work = unit_of_work

    def execute(self, id_solicitud, current_user):
        solicitud = self.unit_of_work.solicitudes_gasto.obtener_por_id(
            id_solicitud
        )
        if not solicitud:
            raise SolicitudGastoNoEncontrada()

        id_usuario = current_user.id_usuario
        tipo_usuario = getattr(current_user, "id_tipo_usuario", None)

        if tipo_usuario in TIPOS_PARENTALES:
            vinculo = validar_padre_vinculado(
                self.unit_of_work,
                id_usuario,
                solicitud.id_usuario_dependiente,
            )
            if (
                solicitud.id_usuario_parental != id_usuario
                or solicitud.id_control != vinculo.id_control
            ):
                raise SolicitudGastoNoAutorizada()
            return solicitud

        if (
            tipo_usuario == HIJO
            and solicitud.id_usuario_dependiente == id_usuario
        ):
            return solicitud

        raise SolicitudGastoNoAutorizada()
