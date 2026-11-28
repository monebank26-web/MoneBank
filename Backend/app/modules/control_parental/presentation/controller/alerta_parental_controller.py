from fastapi import Depends

from app.core.database.unit_of_work import UnitOfWork
from app.core.dependencies.repositories import get_unit_of_work
from app.modules.control_parental.application.use_cases.obtener_alertas_parentales import (
    ObtenerAlertasParentales,
)


class AlertaParentalController:

    def __init__(self, unit_of_work: UnitOfWork):
        self.unit_of_work = unit_of_work

    def obtener_alertas(self, current_user, id_hijo=None):
        return ObtenerAlertasParentales(self.unit_of_work).execute(
            current_user.id_usuario,
            id_hijo,
        )


def get_alerta_parental_controller(
    unit_of_work: UnitOfWork = Depends(get_unit_of_work),
) -> AlertaParentalController:
    return AlertaParentalController(unit_of_work)
