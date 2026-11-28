from fastapi import Depends

from app.core.database.unit_of_work import UnitOfWork
from app.core.dependencies.repositories import get_unit_of_work
from app.modules.control_parental.application.use_cases.configurar_limite_parental import (
    ConfigurarLimiteParental,
)
from app.modules.control_parental.application.use_cases.obtener_limite_parental import (
    ObtenerLimiteParental,
)
from app.modules.control_parental.presentation.schema.limite_parental_schema import (
    LimiteParentalRequest,
)


class LimiteParentalController:

    def __init__(self, unit_of_work: UnitOfWork):
        self.unit_of_work = unit_of_work

    def obtener(self, current_user, id_hijo: int):
        return ObtenerLimiteParental(self.unit_of_work).execute(
            current_user.id_usuario,
            id_hijo,
        )

    def configurar(
        self,
        current_user,
        id_hijo: int,
        data: LimiteParentalRequest,
    ):
        try:
            limite = ConfigurarLimiteParental(self.unit_of_work).execute(
                current_user.id_usuario,
                id_hijo,
                data.model_dump(),
            )
            self.unit_of_work.commit()
            return limite
        except Exception:
            self.unit_of_work.rollback()
            raise


def get_limite_parental_controller(
    unit_of_work: UnitOfWork = Depends(get_unit_of_work),
) -> LimiteParentalController:
    return LimiteParentalController(unit_of_work)
