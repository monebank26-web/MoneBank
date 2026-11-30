from fastapi import APIRouter, Depends

from app.core.security.auth import require_tipo_usuario
from app.core.security.roles import TIPOS_PARENTALES

from app.modules.control_parental.presentation.controller.gestionar_mesada_controller import (
    GestionarMesadaController,
    get_gestionar_mesada_controller,
)
from app.modules.control_parental.presentation.schema.mesada_parental_schema import (
    MesadaEstadoRequest,
    MesadaResponse,
    MesadaUpdate,
)


router = APIRouter(prefix="/control-parental/dashboard", tags=["Gestión de mesadas"])


@router.put("/hijos/{id_hijo}/mesada", response_model=MesadaResponse)
def actualizar_mesada(
    id_hijo: int,
    data: MesadaUpdate,
    current_user=Depends(require_tipo_usuario(*TIPOS_PARENTALES)),
    controller: GestionarMesadaController = Depends(get_gestionar_mesada_controller),
):
    return controller.actualizar_mesada(id_hijo, data, current_user)


@router.delete("/hijos/{id_hijo}/mesada", response_model=MesadaResponse)
def cancelar_mesada(
    id_hijo: int,
    current_user=Depends(require_tipo_usuario(*TIPOS_PARENTALES)),
    controller: GestionarMesadaController = Depends(get_gestionar_mesada_controller),
):
    return controller.cancelar_mesada(id_hijo, current_user)


@router.patch("/hijos/{id_hijo}/mesada/estado", response_model=MesadaResponse)
def cambiar_estado_mesada(
    id_hijo: int,
    data: MesadaEstadoRequest,
    current_user=Depends(require_tipo_usuario(*TIPOS_PARENTALES)),
    controller: GestionarMesadaController = Depends(get_gestionar_mesada_controller),
):
    return controller.cambiar_estado_mesada(id_hijo, data, current_user)
