from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from app.modules.control_parental.application.use_cases.aprobar_solicitud_gasto import (
    AprobarSolicitudGasto,
)
from app.modules.control_parental.application.use_cases.rechazar_solicitud_gasto import (
    RechazarSolicitudGasto,
)
from app.modules.control_parental.domain.entity.solicitud_gasto import (
    ESTADO_APROBADA,
    ESTADO_RECHAZADA,
    SolicitudGasto,
)
from app.shared.exceptions.control_parental_errors import (
    SolicitudGastoInvalida,
    SolicitudGastoNoAutorizada,
    SolicitudGastoNoPendiente,
    VinculacionNoEncontrada,
)


def construir_solicitud():
    return SolicitudGasto(
        id_solicitud=1,
        id_control=10,
        id_usuario_dependiente=20,
        id_usuario_parental=30,
        id_cuenta=40,
        monto=Decimal("50000"),
        id_categoria=3,
        descripcion="Mercado",
    )


def construir_vinculo():
    return SimpleNamespace(
        id_control=10,
        id_usuario_parental=30,
        id_usuario_dependiente=20,
        estado="ACTIVO",
    )


VINCULO_POR_DEFECTO = object()


def construir_uow(solicitud=None, vinculo=VINCULO_POR_DEFECTO):
    unit_of_work = Mock()
    unit_of_work.solicitudes_gasto.obtener_por_id.return_value = (
        solicitud or construir_solicitud()
    )
    unit_of_work.solicitudes_gasto.actualizar.side_effect = lambda valor: valor
    unit_of_work.usuarios.get_by_id.side_effect = lambda id_usuario: (
        SimpleNamespace(
            id_usuario=id_usuario,
            id_tipo_usuario=1 if id_usuario == 30 else 2,
        )
    )
    unit_of_work.parentales.obtener_vinculo.return_value = (
        construir_vinculo() if vinculo is VINCULO_POR_DEFECTO else vinculo
    )
    return unit_of_work


@patch(
    "app.modules.control_parental.application.use_cases."
    "aprobar_solicitud_gasto.RegistrarGasto"
)
def test_aprobar_registra_gasto_y_actualiza_solicitud(mock_registrar_gasto):
    unit_of_work = construir_uow()
    mock_registrar_gasto.return_value.execute.return_value = SimpleNamespace(
        id_transaccion=77
    )

    resultado = AprobarSolicitudGasto(unit_of_work).execute(1, 30)

    datos = mock_registrar_gasto.return_value.execute.call_args.args[0]
    mock_registrar_gasto.assert_called_once_with(unit_of_work.transacciones)
    assert datos["monto"] == Decimal("50000")
    assert datos["id_cuenta"] == 40
    assert datos["id_categoria"] == 3
    assert datos["id_ahorro"] is None
    assert resultado.estado == ESTADO_APROBADA
    assert resultado.id_transaccion == 77
    assert resultado.fecha_decision is not None
    unit_of_work.solicitudes_gasto.actualizar.assert_called_once()


@patch(
    "app.modules.control_parental.application.use_cases."
    "aprobar_solicitud_gasto.RegistrarGasto"
)
def test_aprobar_sin_transaccion_generada_falla(mock_registrar_gasto):
    unit_of_work = construir_uow()
    mock_registrar_gasto.return_value.execute.return_value = {}

    with pytest.raises(SolicitudGastoInvalida):
        AprobarSolicitudGasto(unit_of_work).execute(1, 30)

    unit_of_work.solicitudes_gasto.actualizar.assert_not_called()


@patch(
    "app.modules.control_parental.application.use_cases."
    "aprobar_solicitud_gasto.RegistrarGasto"
)
def test_aprobar_solicitud_ya_decidida_falla(mock_registrar_gasto):
    solicitud = construir_solicitud().aprobar(11)
    unit_of_work = construir_uow(solicitud=solicitud)

    with pytest.raises(SolicitudGastoNoPendiente):
        AprobarSolicitudGasto(unit_of_work).execute(1, 30)

    mock_registrar_gasto.assert_not_called()


@patch(
    "app.modules.control_parental.application.use_cases."
    "aprobar_solicitud_gasto.RegistrarGasto"
)
def test_aprobar_padre_de_otro_vinculo_falla(mock_registrar_gasto):
    vinculo = construir_vinculo()
    vinculo.id_control = 99
    unit_of_work = construir_uow(vinculo=vinculo)

    with pytest.raises(SolicitudGastoNoAutorizada):
        AprobarSolicitudGasto(unit_of_work).execute(1, 30)

    mock_registrar_gasto.assert_not_called()


def test_rechazar_actualiza_solicitud_sin_motivo():
    unit_of_work = construir_uow()

    resultado = RechazarSolicitudGasto(unit_of_work).execute(1, 30)

    assert resultado.estado == ESTADO_RECHAZADA
    assert resultado.motivo_rechazo is None
    assert resultado.fecha_decision is not None
    unit_of_work.solicitudes_gasto.actualizar.assert_called_once()


def test_rechazar_padre_no_vinculado_falla():
    unit_of_work = construir_uow(vinculo=None)

    with pytest.raises(VinculacionNoEncontrada):
        RechazarSolicitudGasto(unit_of_work).execute(1, 30)

    unit_of_work.solicitudes_gasto.actualizar.assert_not_called()
