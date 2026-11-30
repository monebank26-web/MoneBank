from app.modules.control_parental.application.use_cases._validaciones_solicitud_gasto import (
    validar_dependiente_con_vinculo,
)
from app.shared.exceptions.control_parental_errors import (
    SolicitudGastoNoAutorizada,
    SolicitudGastoNoEncontrada,
    SolicitudGastoNoPendiente,
)


class CancelarSolicitudGasto:

    def __init__(self, unit_of_work):
        self.unit_of_work = unit_of_work

    def execute(self, id_solicitud, id_dependiente):
        validar_dependiente_con_vinculo(
            self.unit_of_work,
            id_dependiente,
        )

        solicitud = self.unit_of_work.solicitudes_gasto.obtener_por_id(
            id_solicitud
        )
        if not solicitud:
            raise SolicitudGastoNoEncontrada()
        if not solicitud.pertenece_al_dependiente(id_dependiente):
            raise SolicitudGastoNoAutorizada()

        try:
            solicitud.cancelar()
        except ValueError as error:
            raise SolicitudGastoNoPendiente(str(error)) from error

        return self.unit_of_work.solicitudes_gasto.actualizar(solicitud)
