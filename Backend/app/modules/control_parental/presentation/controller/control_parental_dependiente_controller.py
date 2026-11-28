from fastapi import Depends

from app.core.database.unit_of_work import UnitOfWork
from app.core.dependencies.repositories import get_unit_of_work
from app.modules.control_parental.application.use_cases.cancelar_solicitud_gasto import (
    CancelarSolicitudGasto,
)
from app.modules.control_parental.application.use_cases.obtener_panel_dependiente import (
    ObtenerPanelDependiente,
)


class ControlParentalDependienteController:

    def __init__(self, unit_of_work: UnitOfWork):
        self.unit_of_work = unit_of_work

    def obtener_panel(self, current_user):
        return ObtenerPanelDependiente(self.unit_of_work).execute(
            current_user.id_usuario
        )

    def cancelar_solicitud(self, current_user, id_solicitud: int):
        try:
            solicitud = CancelarSolicitudGasto(self.unit_of_work).execute(
                id_solicitud,
                current_user.id_usuario,
            )
            self.unit_of_work.commit()
            return solicitud
        except Exception:
            self.unit_of_work.rollback()
            raise


def get_control_parental_dependiente_controller(
    unit_of_work: UnitOfWork = Depends(get_unit_of_work),
) -> ControlParentalDependienteController:
    return ControlParentalDependienteController(unit_of_work)
