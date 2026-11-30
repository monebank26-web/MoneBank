from fastapi import APIRouter, Depends

from app.core.security.auth import require_tipo_usuario
from app.core.security.roles import HIJO
from app.modules.control_parental.presentation.controller.control_parental_dependiente_controller import (
    ControlParentalDependienteController,
    get_control_parental_dependiente_controller,
)
from app.modules.control_parental.presentation.schema.panel_dependiente_schema import (
    PanelDependienteResponse,
)
from app.modules.control_parental.presentation.schema.solicitud_gasto_schema import (
    SolicitudGastoResponse,
)


router = APIRouter(
    prefix="/control-parental/dependiente",
    tags=["Control parental del dependiente"],
)


@router.get("/panel", response_model=PanelDependienteResponse)
def obtener_panel(
    current_user=Depends(require_tipo_usuario(HIJO)),
    controller: ControlParentalDependienteController = Depends(
        get_control_parental_dependiente_controller
    ),
):
    return controller.obtener_panel(current_user)


@router.post(
    "/solicitudes-gasto/{id_solicitud}/cancelar",
    response_model=SolicitudGastoResponse,
)
def cancelar_solicitud(
    id_solicitud: int,
    current_user=Depends(require_tipo_usuario(HIJO)),
    controller: ControlParentalDependienteController = Depends(
        get_control_parental_dependiente_controller
    ),
):
    return controller.cancelar_solicitud(current_user, id_solicitud)
