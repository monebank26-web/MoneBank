from app.modules.control_parental.application.use_cases._validaciones_decision_solicitud_gasto import (
    validar_solicitud_decidible,
)


class RechazarSolicitudGasto:

    def __init__(self, unit_of_work):
        self.unit_of_work = unit_of_work

    def execute(self, id_solicitud, id_padre):
        solicitud = validar_solicitud_decidible(
            self.unit_of_work,
            id_solicitud,
            id_padre,
        )

        solicitud.rechazar()
        return self.unit_of_work.solicitudes_gasto.actualizar(solicitud)
