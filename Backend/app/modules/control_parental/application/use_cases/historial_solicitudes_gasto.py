from app.core.security.roles import HIJO, TIPOS_PARENTALES
from app.modules.control_parental.application.use_cases._validaciones_solicitud_gasto import (
    validar_padre_vinculado,
    validar_usuario_padre,
)
from app.modules.control_parental.domain.entity.solicitud_gasto import (
    ESTADOS_VALIDOS,
)
from app.shared.exceptions.control_parental_errors import (
    SolicitudGastoInvalida,
    SolicitudGastoNoAutorizada,
)


class ObtenerHistorialSolicitudesGasto:

    def __init__(self, unit_of_work):
        self.unit_of_work = unit_of_work

    def execute(self, current_user, id_dependiente=None, estado=None):
        estado = self._validar_estado(estado)

        id_usuario = current_user.id_usuario
        tipo_usuario = getattr(current_user, "id_tipo_usuario", None)

        if tipo_usuario in TIPOS_PARENTALES:
            validar_usuario_padre(self.unit_of_work, id_usuario)
            solicitudes = self.unit_of_work.solicitudes_gasto.listar_por_padre(
                id_usuario,
                estado,
            )
            if id_dependiente is not None:
                validar_padre_vinculado(
                    self.unit_of_work,
                    id_usuario,
                    id_dependiente,
                )
                solicitudes = [
                    solicitud
                    for solicitud in solicitudes
                    if solicitud.id_usuario_dependiente == id_dependiente
                ]
            return solicitudes

        if tipo_usuario == HIJO:
            if id_dependiente is not None and id_dependiente != id_usuario:
                raise SolicitudGastoNoAutorizada()
            return self.unit_of_work.solicitudes_gasto.listar_por_dependiente(
                id_usuario,
                estado,
            )

        raise SolicitudGastoNoAutorizada()

    @staticmethod
    def _validar_estado(estado):
        if estado is None:
            return None
        estado = estado.upper()
        if estado not in ESTADOS_VALIDOS:
            raise SolicitudGastoInvalida("El estado solicitado no es válido")
        return estado
