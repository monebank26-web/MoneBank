from ._servicios import hash_codigo
from ...domain.entity.solicitud_control_parental import (
    SolicitudControlParental,
)
from app.core.security.roles import HIJO, INDEPENDIENTE
from app.shared.exceptions.control_parental_errors import (
    CodigoInvalido,
    VinculacionNoAutorizada,
    VinculacionNoEncontrada,
)


class ConfirmarDesvinculacionUseCase:
    def __init__(self, repository, unit_of_work):
        self.repository = repository
        self.unit_of_work = unit_of_work

    def _registrar_intento_fallido(self, id_hijo):
        solicitud = (
            self.repository.buscar_solicitud_pendiente_por_solicitante(
                id_hijo,
                SolicitudControlParental.OPERACION_DESVINCULAR,
            )
        )
        if not solicitud:
            return
        try:
            solicitud.registrar_intento_fallido()
        finally:
            self.repository.actualizar_solicitud(solicitud)

    def execute(self, id_hijo, codigo, id_tipo_usuario_hijo=None):
        if (
            id_tipo_usuario_hijo is not None
            and id_tipo_usuario_hijo != HIJO
        ):
            raise VinculacionNoAutorizada()

        solicitud = self.repository.buscar_solicitud_vigente(
            hash_codigo(codigo),
            SolicitudControlParental.OPERACION_DESVINCULAR,
        )

        if not solicitud:
            self._registrar_intento_fallido(id_hijo)
            raise CodigoInvalido()

        if solicitud.id_usuario_solicitante != id_hijo:
            self._registrar_intento_fallido(id_hijo)
            raise CodigoInvalido()

        vinculacion = (
            self.repository.buscar_vinculacion_activa(
                solicitud.id_usuario_destino,
                solicitud.id_usuario_solicitante,
            )
        )

        if not vinculacion:
            raise VinculacionNoEncontrada()

        id_control = vinculacion.id_control

        solicitud.confirmar()
        self.repository.actualizar_solicitud(solicitud)

        vinculacion.desvincular()

        resultado = self.repository.actualizar_vinculacion(
            vinculacion
        )

        self.unit_of_work.limites_parentales.desactivar_por_control(
            id_control
        )
        self.unit_of_work.solicitudes_gasto.cancelar_pendientes_por_control(
            id_control
        )
        self.unit_of_work.mesadas.cancelar_por_control(id_control)

        id_hijo = solicitud.id_usuario_solicitante
        id_padre = vinculacion.id_usuario_parental

        self.unit_of_work.usuarios.update(
            id_hijo,
            {"id_tipo_usuario": INDEPENDIENTE},
        )

        vinculos_restantes = (
            self.repository.listar_vinculaciones(id_padre) or []
        )

        def es_vinculo_del_padre(vinculo):
            if isinstance(vinculo, dict):
                return (
                    vinculo.get("id_usuario_parental") == id_padre
                    and vinculo.get("id_control") != id_control
                )
            return (
                getattr(vinculo, "id_usuario_parental", None) == id_padre
                and getattr(vinculo, "id_control", None) != id_control
            )

        padre_sigue_vinculado = any(
            es_vinculo_del_padre(vinculo)
            for vinculo in vinculos_restantes
        )
        if not padre_sigue_vinculado:
            self.unit_of_work.usuarios.update(
                id_padre,
                {"id_tipo_usuario": INDEPENDIENTE},
            )

        return resultado
