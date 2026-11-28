from fastapi import APIRouter, Depends

from app.core.security.auth import require_tipo_usuario
from app.core.security.roles import HIJO, TIPOS_PARENTALES
from app.modules.control_parental.presentation.controller.solicitud_gasto_controller import (
    SolicitudGastoController,
    get_solicitud_gasto_controller,
)
from app.modules.control_parental.presentation.schema.solicitud_gasto_schema import (
    SolicitudGastoCreate,
    SolicitudGastoResponse,
)


router = APIRouter(
    prefix="/control-parental",
    tags=["Solicitudes de gasto parentales"],
)


@router.post(
    "/solicitudes-gasto",
    response_model=SolicitudGastoResponse,
    status_code=201,
)
def crear_solicitud_gasto(
    data: SolicitudGastoCreate,
    current_user=Depends(require_tipo_usuario(HIJO)),
    controller: SolicitudGastoController = Depends(
        get_solicitud_gasto_controller
    ),
):
    return controller.crear_solicitud(data, current_user)


@router.get(
    "/solicitudes-gasto/pendientes",
    response_model=list[SolicitudGastoResponse],
)
def listar_solicitudes_pendientes(
    id_dependiente: int | None = None,
    current_user=Depends(require_tipo_usuario(*TIPOS_PARENTALES)),
    controller: SolicitudGastoController = Depends(
        get_solicitud_gasto_controller
    ),
):
    return controller.listar_pendientes(current_user, id_dependiente)


@router.get(
    "/solicitudes-gasto/historial",
    response_model=list[SolicitudGastoResponse],
)
def obtener_historial_solicitudes(
    id_dependiente: int | None = None,
    estado: str | None = None,
    current_user=Depends(require_tipo_usuario(*TIPOS_PARENTALES, HIJO)),
    controller: SolicitudGastoController = Depends(
        get_solicitud_gasto_controller
    ),
):
    return controller.obtener_historial(
        current_user,
        id_dependiente,
        estado,
    )


@router.post(
    "/solicitudes-gasto/{id_solicitud}/aprobar",
    response_model=SolicitudGastoResponse,
)
def aprobar_solicitud_gasto(
    id_solicitud: int,
    current_user=Depends(require_tipo_usuario(*TIPOS_PARENTALES)),
    controller: SolicitudGastoController = Depends(
        get_solicitud_gasto_controller
    ),
):
    return controller.aprobar_solicitud(id_solicitud, current_user)


@router.post(
    "/solicitudes-gasto/{id_solicitud}/rechazar",
    response_model=SolicitudGastoResponse,
)
def rechazar_solicitud_gasto(
    id_solicitud: int,
    current_user=Depends(require_tipo_usuario(*TIPOS_PARENTALES)),
    controller: SolicitudGastoController = Depends(
        get_solicitud_gasto_controller
    ),
):
    return controller.rechazar_solicitud(id_solicitud, current_user)


@router.get(
    "/solicitudes-gasto/{id_solicitud}",
    response_model=SolicitudGastoResponse,
)
def obtener_solicitud_gasto(
    id_solicitud: int,
    current_user=Depends(require_tipo_usuario(*TIPOS_PARENTALES, HIJO)),
    controller: SolicitudGastoController = Depends(
        get_solicitud_gasto_controller
    ),
):
    return controller.obtener_solicitud(id_solicitud, current_user)
