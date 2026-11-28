from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.modules.control_parental.application.use_cases.historial_solicitudes_gasto import (
    ObtenerHistorialSolicitudesGasto,
)
from app.shared.exceptions.control_parental_errors import (
    SolicitudGastoInvalida,
    SolicitudGastoNoAutorizada,
)


def construir_uow():
    unit_of_work = Mock()
    unit_of_work.usuarios.get_by_id.side_effect = lambda id_usuario: (
        SimpleNamespace(id_usuario=id_usuario, id_tipo_usuario=1)
    )
    return unit_of_work


def test_padre_ve_historial_y_filtra_dependiente():
    unit_of_work = construir_uow()
    propia = SimpleNamespace(id_usuario_dependiente=20)
    otra = SimpleNamespace(id_usuario_dependiente=21)
    unit_of_work.solicitudes_gasto.listar_por_padre.return_value = [
        propia,
        otra,
    ]
    current_user = SimpleNamespace(id_usuario=30, id_tipo_usuario=1)

    resultado = ObtenerHistorialSolicitudesGasto(unit_of_work).execute(
        current_user,
        id_dependiente=20,
        estado="aprobada",
    )

    assert resultado == [propia]
    unit_of_work.solicitudes_gasto.listar_por_padre.assert_called_once_with(
        30,
        "APROBADA",
    )


def test_dependiente_ve_solo_su_historial():
    unit_of_work = construir_uow()
    solicitudes = [SimpleNamespace(id_usuario_dependiente=20)]
    unit_of_work.solicitudes_gasto.listar_por_dependiente.return_value = (
        solicitudes
    )
    current_user = SimpleNamespace(id_usuario=20, id_tipo_usuario=2)

    resultado = ObtenerHistorialSolicitudesGasto(unit_of_work).execute(
        current_user
    )

    assert resultado == solicitudes
    unit_of_work.solicitudes_gasto.listar_por_dependiente.assert_called_once_with(
        20,
        None,
    )


def test_dependiente_no_puede_consultar_otro_historial():
    unit_of_work = construir_uow()
    current_user = SimpleNamespace(id_usuario=20, id_tipo_usuario=2)

    with pytest.raises(SolicitudGastoNoAutorizada):
        ObtenerHistorialSolicitudesGasto(unit_of_work).execute(
            current_user,
            id_dependiente=21,
        )

    unit_of_work.solicitudes_gasto.listar_por_dependiente.assert_not_called()


def test_estado_invalido_falla():
    unit_of_work = construir_uow()
    current_user = SimpleNamespace(id_usuario=20, id_tipo_usuario=2)

    with pytest.raises(SolicitudGastoInvalida):
        ObtenerHistorialSolicitudesGasto(unit_of_work).execute(
            current_user,
            estado="OTRO",
        )


def test_independiente_ve_historial_como_padre():
    unit_of_work = construir_uow()
    solicitudes = [SimpleNamespace(id_usuario_dependiente=20)]
    unit_of_work.solicitudes_gasto.listar_por_padre.return_value = solicitudes
    current_user = SimpleNamespace(id_usuario=30, id_tipo_usuario=3)

    resultado = ObtenerHistorialSolicitudesGasto(unit_of_work).execute(
        current_user
    )

    assert resultado == solicitudes
    unit_of_work.solicitudes_gasto.listar_por_padre.assert_called_once_with(
        30,
        None,
    )


def test_tipo_no_autorizado_falla():
    unit_of_work = construir_uow()
    current_user = SimpleNamespace(id_usuario=40, id_tipo_usuario=0)

    with pytest.raises(SolicitudGastoNoAutorizada):
        ObtenerHistorialSolicitudesGasto(unit_of_work).execute(current_user)
