from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.modules.control_parental.application.use_cases.listar_solicitudes_gasto import (
    ListarSolicitudesGastoPendientes,
    ObtenerSolicitudGasto,
)
from app.modules.control_parental.domain.entity.solicitud_gasto import SolicitudGasto
from app.shared.exceptions.control_parental_errors import (
    SolicitudGastoNoAutorizada,
    SolicitudGastoNoEncontrada,
    VinculacionNoEncontrada,
)


def construir_solicitud(id_control=10, id_padre=30, id_dependiente=20):
    return SolicitudGasto(
        id_solicitud=1,
        id_control=id_control,
        id_usuario_dependiente=id_dependiente,
        id_usuario_parental=id_padre,
        id_cuenta=40,
        monto=Decimal("50000"),
    )


def construir_uow():
    unit_of_work = Mock()
    unit_of_work.usuarios.get_by_id.side_effect = lambda id_usuario: (
        SimpleNamespace(
            id_usuario=id_usuario,
            id_tipo_usuario=2 if id_usuario == 20 else 1,
        )
    )
    vinculo = SimpleNamespace(
        id_control=10,
        id_usuario_parental=30,
        id_usuario_dependiente=20,
        estado="ACTIVO",
    )
    unit_of_work.parentales.obtener_vinculo.return_value = vinculo
    return unit_of_work, vinculo


def test_listar_pendientes_del_padre_usa_consulta_por_padre():
    unit_of_work, _ = construir_uow()
    solicitud = construir_solicitud()
    unit_of_work.solicitudes_gasto.listar_pendientes_por_padre.return_value = [
        solicitud
    ]

    resultado = ListarSolicitudesGastoPendientes(unit_of_work).execute(30)

    assert resultado == [solicitud]
    unit_of_work.solicitudes_gasto.listar_pendientes_por_padre.assert_called_once_with(
        30
    )


def test_listar_pendientes_por_dependiente_filtra_otro_vinculo():
    unit_of_work, _ = construir_uow()
    propia = construir_solicitud()
    ajena = construir_solicitud(id_control=99, id_padre=30)
    unit_of_work.solicitudes_gasto.listar_pendientes_por_dependiente.return_value = [
        propia,
        ajena,
    ]

    resultado = ListarSolicitudesGastoPendientes(unit_of_work).execute(30, 20)

    assert resultado == [propia]
    unit_of_work.parentales.obtener_vinculo.assert_called_once_with(30, 20)


def test_listar_pendientes_rechaza_padre_no_vinculado():
    unit_of_work, _ = construir_uow()
    unit_of_work.parentales.obtener_vinculo.return_value = None

    with pytest.raises(VinculacionNoEncontrada):
        ListarSolicitudesGastoPendientes(unit_of_work).execute(30, 20)


def test_obtener_detalle_solicitud_inexistente_falla():
    unit_of_work, _ = construir_uow()
    unit_of_work.solicitudes_gasto.obtener_por_id.return_value = None
    current_user = SimpleNamespace(id_usuario=30, id_tipo_usuario=1)

    with pytest.raises(SolicitudGastoNoEncontrada):
        ObtenerSolicitudGasto(unit_of_work).execute(1, current_user)


def test_obtener_detalle_permitido_al_padre_vinculado():
    unit_of_work, _ = construir_uow()
    solicitud = construir_solicitud()
    unit_of_work.solicitudes_gasto.obtener_por_id.return_value = solicitud
    current_user = SimpleNamespace(id_usuario=30, id_tipo_usuario=1)

    resultado = ObtenerSolicitudGasto(unit_of_work).execute(1, current_user)

    assert resultado is solicitud


def test_obtener_detalle_rechaza_padre_no_vinculado():
    unit_of_work, _ = construir_uow()
    unit_of_work.solicitudes_gasto.obtener_por_id.return_value = construir_solicitud()
    unit_of_work.parentales.obtener_vinculo.return_value = None
    current_user = SimpleNamespace(id_usuario=30, id_tipo_usuario=1)

    with pytest.raises(VinculacionNoEncontrada):
        ObtenerSolicitudGasto(unit_of_work).execute(1, current_user)


def test_obtener_detalle_permitido_al_dependiente():
    unit_of_work, _ = construir_uow()
    solicitud = construir_solicitud()
    unit_of_work.solicitudes_gasto.obtener_por_id.return_value = solicitud
    current_user = SimpleNamespace(id_usuario=20, id_tipo_usuario=2)

    resultado = ObtenerSolicitudGasto(unit_of_work).execute(1, current_user)

    assert resultado is solicitud


def test_obtener_detalle_rechaza_otro_dependiente():
    unit_of_work, _ = construir_uow()
    unit_of_work.solicitudes_gasto.obtener_por_id.return_value = construir_solicitud()
    current_user = SimpleNamespace(id_usuario=21, id_tipo_usuario=2)

    with pytest.raises(SolicitudGastoNoAutorizada):
        ObtenerSolicitudGasto(unit_of_work).execute(1, current_user)
