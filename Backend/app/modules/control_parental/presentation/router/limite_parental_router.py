from fastapi import APIRouter, Depends

from app.core.security.auth import require_tipo_usuario
from app.core.security.roles import TIPOS_PARENTALES
from app.modules.control_parental.presentation.controller.limite_parental_controller import (
    LimiteParentalController,
    get_limite_parental_controller,
)
from app.modules.control_parental.presentation.schema.limite_parental_schema import (
    LimiteParentalRequest,
    LimiteParentalResponse,
)


router = APIRouter(
    prefix="/control-parental",
    tags=["Límites parentales"],
)


@router.get(
    "/hijos/{id_hijo}/limite",
    response_model=LimiteParentalResponse | None,
)
def obtener_limite_parental(
    id_hijo: int,
    current_user=Depends(require_tipo_usuario(*TIPOS_PARENTALES)),
    controller: LimiteParentalController = Depends(
        get_limite_parental_controller
    ),
):
    return controller.obtener(current_user, id_hijo)


@router.put(
    "/hijos/{id_hijo}/limite",
    response_model=LimiteParentalResponse,
)
def configurar_limite_parental(
    id_hijo: int,
    data: LimiteParentalRequest,
    current_user=Depends(require_tipo_usuario(*TIPOS_PARENTALES)),
    controller: LimiteParentalController = Depends(
        get_limite_parental_controller
    ),
):
    return controller.configurar(current_user, id_hijo, data)
