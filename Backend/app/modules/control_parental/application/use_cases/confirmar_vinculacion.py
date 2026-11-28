from ._servicios import hash_codigo
from ...domain.entity.control_parental import ControlParental
from ...domain.entity.solicitud_control_parental import SolicitudControlParental
from app.core.security.roles import HIJO, PADRE, TIPOS_PARENTALES
from app.shared.exceptions.control_parental_errors import (
    CodigoInvalido,
    VinculacionDuplicada,
    VinculacionNoAutorizada,
)


class ConfirmarVinculacionUseCase:
    def __init__(self, repository, unit_of_work):
        self.repository = repository
        self.unit_of_work = unit_of_work

    def _registrar_intento_fallido(self, id_padre):
        solicitud = (
            self.repository.buscar_solicitud_pendiente_por_solicitante(
                id_padre,
                SolicitudControlParental.OPERACION_VINCULAR,
            )
        )
        if not solicitud:
            return
        try:
            solicitud.registrar_intento_fallido()
        finally:
            self.repository.actualizar_solicitud(solicitud)

    def execute(self, id_padre, codigo, id_tipo_usuario_padre=None):
        if (
            id_tipo_usuario_padre is not None
            and id_tipo_usuario_padre not in TIPOS_PARENTALES
        ):
            raise VinculacionNoAutorizada()

        solicitud = self.repository.buscar_solicitud_vigente(
            hash_codigo(codigo),
            SolicitudControlParental.OPERACION_VINCULAR,
        )
        if not solicitud:
            self._registrar_intento_fallido(id_padre)
            raise CodigoInvalido()
        if solicitud.id_usuario_solicitante != id_padre:
            self._registrar_intento_fallido(id_padre)
            raise CodigoInvalido()

        id_hijo = solicitud.id_usuario_destino
        if self.repository.buscar_vinculacion_activa(id_padre, id_hijo):
            solicitud.cancelar()
            self.repository.actualizar_solicitud(solicitud)
            raise VinculacionDuplicada()

        solicitud.confirmar()
        self.repository.actualizar_solicitud(solicitud)
        vinculacion = ControlParental.crear(id_padre, id_hijo)
        resultado = self.repository.guardar_vinculacion(vinculacion)

        # La vinculación define el tipo efectivo de ambas cuentas.
        self.unit_of_work.usuarios.update(
            id_padre,
            {"id_tipo_usuario": PADRE},
        )
        self.unit_of_work.usuarios.update(
            id_hijo,
            {"id_tipo_usuario": HIJO},
        )

        return resultado
