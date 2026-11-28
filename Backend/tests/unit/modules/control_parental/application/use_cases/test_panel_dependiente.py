from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.modules.control_parental.application.use_cases.cancelar_solicitud_gasto import (
    CancelarSolicitudGasto,
)
from app.modules.control_parental.application.use_cases.obtener_panel_dependiente import (
    ObtenerPanelDependiente,
)
from app.modules.control_parental.domain.entity.solicitud_gasto import (
    ESTADO_APROBADA,
    ESTADO_PENDIENTE,
    SolicitudGasto,
)
from app.shared.exceptions.control_parental_errors import (
    SolicitudGastoNoAutorizada,
    SolicitudGastoNoEncontrada,
    SolicitudGastoNoPendiente,
    VinculacionNoEncontrada,
)


def construir_uow(vinculo=None):
    unit_of_work = Mock()
    unit_of_work.usuarios.get_by_id.side_effect = lambda id_usuario: (
        SimpleNamespace(
            id_usuario=id_usuario,
            id_tipo_usuario=2 if id_usuario == 20 else 1,
            nombres="Ana" if id_usuario == 20 else "Luis",
            apellidos="López" if id_usuario == 20 else "Pérez",
        )
    )
    unit_of_work.parentales.obtener_vinculo_activo_por_dependiente.return_value = (
        SimpleNamespace(
            id_control=10,
            id_usuario_parental=30,
            id_usuario_dependiente=20,
        )
        if vinculo is None
        else vinculo
    )
    return unit_of_work


def construir_solicitud(estado=ESTADO_PENDIENTE):
    return SolicitudGasto(
        id_solicitud=5,
        id_control=10,
        id_usuario_dependiente=20,
        id_usuario_parental=30,
        id_cuenta=40,
        monto=Decimal("50000"),
        estado=estado,
        fecha_creacion=datetime(2026, 1, 10, 10, 0),
    )


def test_panel_dependiente_devuelve_configuracion_del_vinculo():
    unit_of_work = construir_uow()
    limite = SimpleNamespace(id_limite=8)
    solicitud = construir_solicitud()
    permisos = [SimpleNamespace(nombre_permiso="CONSULTAR_SALDO", permitido=True)]
    unit_of_work.limites_parentales.obtener_por_control.return_value = limite
    unit_of_work.parentales.listar_permisos.return_value = permisos
    unit_of_work.solicitudes_gasto.listar_pendientes_por_dependiente.return_value = [
        solicitud
    ]

    panel = ObtenerPanelDependiente(unit_of_work).execute(20)

    assert panel["id_control"] == 10
    assert panel["padre_nombre"] == "Luis Pérez"
    assert panel["limite"] is limite
    assert panel["permisos"] == permisos
    assert panel["solicitudes_pendientes"] == [solicitud]


def test_panel_dependiente_sin_vinculo_falla():
    unit_of_work = construir_uow(vinculo=False)

    with pytest.raises(VinculacionNoEncontrada):
        ObtenerPanelDependiente(unit_of_work).execute(20)


def test_cancelar_solicitud_pendiente():
    unit_of_work = construir_uow()
    solicitud = construir_solicitud()
    unit_of_work.solicitudes_gasto.obtener_por_id.return_value = solicitud
    unit_of_work.solicitudes_gasto.actualizar.side_effect = lambda valor: valor

    cancelada = CancelarSolicitudGasto(unit_of_work).execute(5, 20)

    assert cancelada.estado == "CANCELADA"
    assert cancelada.fecha_decision is not None
    unit_of_work.solicitudes_gasto.actualizar.assert_called_once()


def test_cancelar_solicitud_ajena_falla():
    unit_of_work = construir_uow()
    solicitud = construir_solicitud()
    solicitud.id_usuario_dependiente = 21
    unit_of_work.solicitudes_gasto.obtener_por_id.return_value = solicitud

    with pytest.raises(SolicitudGastoNoAutorizada):
        CancelarSolicitudGasto(unit_of_work).execute(5, 20)


def test_cancelar_solicitud_inexistente_falla():
    unit_of_work = construir_uow()
    unit_of_work.solicitudes_gasto.obtener_por_id.return_value = None

    with pytest.raises(SolicitudGastoNoEncontrada):
        CancelarSolicitudGasto(unit_of_work).execute(5, 20)


def test_cancelar_solicitud_ya_decidida_falla():
    unit_of_work = construir_uow()
    solicitud = construir_solicitud(estado=ESTADO_APROBADA)
    unit_of_work.solicitudes_gasto.obtener_por_id.return_value = solicitud

    with pytest.raises(SolicitudGastoNoPendiente):
        CancelarSolicitudGasto(unit_of_work).execute(5, 20)
