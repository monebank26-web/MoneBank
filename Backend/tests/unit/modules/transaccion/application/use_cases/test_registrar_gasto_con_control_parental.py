from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from app.modules.control_parental.domain.entity.limite_parental import (
    ACCION_BLOQUEAR,
    ACCION_REQUIERE_APROBACION,
    ESTADO_INACTIVO,
    LimiteParental,
)
from app.modules.transaccion.application.use_cases.registrar_gasto_con_control_parental import (
    RegistrarGastoConControlParental,
)
from app.shared.exceptions.control_parental_errors import (
    GastoBloqueadoPorControlParental,
)


@pytest.fixture(autouse=True)
def rangos_fijos(monkeypatch):
    monkeypatch.setattr(
        LimiteParental,
        "rango_semanal",
        staticmethod(lambda: (date(2026, 1, 5), date(2026, 1, 11))),
    )
    monkeypatch.setattr(
        LimiteParental,
        "rango_mensual",
        staticmethod(lambda: (date(2026, 1, 1), date(2026, 1, 31))),
    )


def datos_validos():
    return {
        "monto": Decimal("50000"),
        "fecha": date(2026, 1, 10),
        "descripcion": "Mercado",
        "id_tipo_transaccion": None,
        "id_cuenta": 40,
        "id_categoria": 3,
        "id_ahorro": None,
    }


def construir_vinculo():
    return SimpleNamespace(
        id_control=10,
        id_usuario_dependiente=20,
        id_usuario_parental=30,
        estado="ACTIVO",
    )


def construir_limite(accion=ACCION_BLOQUEAR, estado="ACTIVO"):
    return LimiteParental(
        id_limite=1,
        id_control=10,
        id_usuario_dependiente=20,
        id_usuario_parental=30,
        limite_semanal=Decimal("100000"),
        limite_mensual=Decimal("200000"),
        accion_exceso=accion,
        estado=estado,
    ).validar()


def construir_uow(vinculo=None, limite=None, consumos=None, permisos=None):
    unit_of_work = Mock()
    unit_of_work.parentales.obtener_vinculo_activo_por_dependiente.return_value = (
        vinculo
    )
    unit_of_work.parentales.listar_permisos.return_value = permisos or []
    unit_of_work.limites_parentales.obtener_activo_por_dependiente.return_value = (
        limite
    )
    unit_of_work.limites_parentales.obtener_consumo.side_effect = (
        consumos or [Decimal("0"), Decimal("0")]
    )
    return unit_of_work


@patch(
    "app.modules.transaccion.application.use_cases."
    "registrar_gasto_con_control_parental.RegistrarGasto"
)
def test_sin_vinculo_registra_gasto_normal(mock_registrar_gasto):
    unit_of_work = construir_uow()
    esperado = {"id_transaccion": 1}
    mock_registrar_gasto.return_value.execute.return_value = esperado

    resultado = RegistrarGastoConControlParental(unit_of_work).execute(
        datos_validos(), 6
    )

    assert resultado is esperado
    mock_registrar_gasto.assert_called_once_with(unit_of_work.transacciones)
    unit_of_work.parentales.listar_permisos.assert_not_called()
    unit_of_work.limites_parentales.obtener_consumo.assert_not_called()


@patch(
    "app.modules.transaccion.application.use_cases."
    "registrar_gasto_con_control_parental.RegistrarGasto"
)
def test_dependiente_sin_limite_registra_gasto(mock_registrar_gasto):
    unit_of_work = construir_uow(vinculo=construir_vinculo())
    esperado = {"id_transaccion": 2}
    mock_registrar_gasto.return_value.execute.return_value = esperado

    resultado = RegistrarGastoConControlParental(unit_of_work).execute(
        datos_validos(), 20
    )

    assert resultado is esperado
    unit_of_work.parentales.listar_permisos.assert_called_once_with(10)
    unit_of_work.limites_parentales.obtener_consumo.assert_not_called()


@patch(
    "app.modules.transaccion.application.use_cases."
    "registrar_gasto_con_control_parental.RegistrarGasto"
)
def test_permiso_bloquea_gasto(mock_registrar_gasto):
    permiso = SimpleNamespace(nombre_permiso="BLOQUEAR_GASTOS", permitido=True)
    unit_of_work = construir_uow(
        vinculo=construir_vinculo(),
        permisos=[permiso],
    )

    with pytest.raises(GastoBloqueadoPorControlParental):
        RegistrarGastoConControlParental(unit_of_work).execute(
            datos_validos(), 20
        )

    mock_registrar_gasto.assert_not_called()
    unit_of_work.limites_parentales.obtener_consumo.assert_not_called()


@patch(
    "app.modules.transaccion.application.use_cases."
    "registrar_gasto_con_control_parental.RegistrarGasto"
)
def test_limite_excedido_con_accion_bloquear(mock_registrar_gasto):
    unit_of_work = construir_uow(
        vinculo=construir_vinculo(),
        limite=construir_limite(ACCION_BLOQUEAR),
        consumos=[Decimal("60000"), Decimal("60000")],
    )

    with pytest.raises(GastoBloqueadoPorControlParental):
        RegistrarGastoConControlParental(unit_of_work).execute(
            datos_validos(), 20
        )

    mock_registrar_gasto.assert_not_called()


@patch(
    "app.modules.transaccion.application.use_cases."
    "registrar_gasto_con_control_parental.RegistrarGasto"
)
@patch(
    "app.modules.transaccion.application.use_cases."
    "registrar_gasto_con_control_parental.CrearSolicitudGasto"
)
def test_limite_excedido_crea_solicitud_sin_registrar_gasto(
    mock_crear_solicitud,
    mock_registrar_gasto,
):
    solicitud = SimpleNamespace(id_solicitud=7, estado="PENDIENTE")
    unit_of_work = construir_uow(
        vinculo=construir_vinculo(),
        limite=construir_limite(ACCION_REQUIERE_APROBACION),
        consumos=[Decimal("60000"), Decimal("60000")],
    )
    mock_crear_solicitud.return_value.execute.return_value = solicitud

    resultado = RegistrarGastoConControlParental(unit_of_work).execute(
        datos_validos(), 20
    )

    assert resultado is solicitud
    mock_crear_solicitud.return_value.execute.assert_called_once_with(
        20,
        {
            "monto": Decimal("50000"),
            "id_cuenta": 40,
            "id_categoria": 3,
            "descripcion": "Mercado",
        },
    )
    mock_registrar_gasto.assert_not_called()


@patch(
    "app.modules.transaccion.application.use_cases."
    "registrar_gasto_con_control_parental.RegistrarGasto"
)
def test_limite_no_excedido_registra_gasto(mock_registrar_gasto):
    unit_of_work = construir_uow(
        vinculo=construir_vinculo(),
        limite=construir_limite(),
        consumos=[Decimal("10000"), Decimal("30000")],
    )
    esperado = {"id_transaccion": 3}
    mock_registrar_gasto.return_value.execute.return_value = esperado

    resultado = RegistrarGastoConControlParental(unit_of_work).execute(
        datos_validos(), 20
    )

    assert resultado is esperado
    mock_registrar_gasto.assert_called_once_with(unit_of_work.transacciones)
    assert unit_of_work.limites_parentales.obtener_consumo.call_count == 2


@patch(
    "app.modules.transaccion.application.use_cases."
    "registrar_gasto_con_control_parental.RegistrarGasto"
)
def test_limite_inactivo_no_se_valida(mock_registrar_gasto):
    unit_of_work = construir_uow(
        vinculo=construir_vinculo(),
        limite=construir_limite(estado=ESTADO_INACTIVO),
    )

    RegistrarGastoConControlParental(unit_of_work).execute(
        datos_validos(), 20
    )

    unit_of_work.limites_parentales.obtener_consumo.assert_not_called()
    mock_registrar_gasto.assert_called_once_with(unit_of_work.transacciones)
