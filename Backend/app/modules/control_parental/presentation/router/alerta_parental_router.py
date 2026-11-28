from fastapi import APIRouter, Depends

from app.core.security.auth import require_tipo_usuario
from app.core.security.roles import TIPOS_PARENTALES
from app.modules.control_parental.presentation.controller.alerta_parental_controller import (
    AlertaParentalController,
    get_alerta_parental_controller,
)
from app.modules.control_parental.presentation.schema.alerta_parental_schema import (
    AlertaParentalResponse,
)


router = APIRouter(
    prefix="/control-parental/dashboard",
    tags=["Alertas parentales"],
)


@router.get("/alertas", response_model=list[AlertaParentalResponse])
def obtener_alertas(
    current_user=Depends(require_tipo_usuario(*TIPOS_PARENTALES)),
    controller: AlertaParentalController = Depends(
        get_alerta_parental_controller
    ),
):
    return controller.obtener_alertas(current_user)


@router.get(
    "/hijos/{id_hijo}/alertas",
    response_model=list[AlertaParentalResponse],
)
def obtener_alertas_del_hijo(
    id_hijo: int,
    current_user=Depends(require_tipo_usuario(*TIPOS_PARENTALES)),
    controller: AlertaParentalController = Depends(
        get_alerta_parental_controller
    ),
):
    return controller.obtener_alertas(current_user, id_hijo)
