from datetime import date, datetime
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.modules.control_parental.application.use_cases.obtener_alertas_parentales import (
    ObtenerAlertasParentales,
)
from app.modules.control_parental.domain.entity.limite_parental import (
    LimiteParental,
)
from app.shared.exceptions.control_parental_errors import (
    SolicitudGastoNoAutorizada,
    VinculacionNoEncontrada,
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


def construir_vinculo():
    return SimpleNamespace(
        id_control=10,
        id_usuario_parental=30,
        id_usuario_dependiente=20,
        estado="ACTIVO",
    )


def construir_solicitud():
    return SimpleNamespace(
        id_solicitud=5,
        id_control=10,
        id_usuario_parental=30,
        id_usuario_dependiente=20,
        fecha_creacion=datetime(2026, 1, 10, 10, 0),
    )


def construir_limite():
    return LimiteParental(
        id_limite=1,
        id_control=10,
        id_usuario_dependiente=20,
        id_usuario_parental=30,
        limite_semanal=Decimal("100000"),
        limite_mensual=Decimal("200000"),
    ).validar()


def construir_uow(
    permitido=True,
    vinculo=None,
    solicitudes=None,
    limite=None,
    consumos=None,
):
    unit_of_work = Mock()
    unit_of_work.parentales.listar_hijos.return_value = [
        {
            "id_usuario": 20,
            "nombres": "Ana",
            "apellidos": "López",
        }
    ]
    unit_of_work.parentales.obtener_vinculo.return_value = (
        construir_vinculo() if vinculo is None else vinculo
    )
    unit_of_work.parentales.listar_permisos.return_value = [
        SimpleNamespace(
            nombre_permiso="CONSULTAR_TRANSACCIONES",
            permitido=permitido,
        )
    ]
    unit_of_work.usuarios.get_by_id.side_effect = lambda id_usuario: (
        SimpleNamespace(
            id_usuario=id_usuario,
            id_tipo_usuario=1 if id_usuario == 30 else 2,
            nombres="Ana" if id_usuario == 20 else "",
            apellidos="López" if id_usuario == 20 else "",
        )
    )
    unit_of_work.solicitudes_gasto.listar_pendientes_por_dependiente.return_value = (
        solicitudes if solicitudes is not None else [construir_solicitud()]
    )
    unit_of_work.cuentas.get_cuenta_por_usuario.return_value = SimpleNamespace(
        id_cuenta=40
    )
    unit_of_work.limites_parentales.obtener_activo_por_dependiente.return_value = (
        construir_limite() if limite is None else limite
    )
    unit_of_work.limites_parentales.obtener_consumo.side_effect = (
        consumos if consumos is not None else [Decimal("90000"), Decimal("150000")]
    )
    return unit_of_work


def test_alertas_agregadas_incluyen_solicitud_y_limite_preventivo():
    unit_of_work = construir_uow()

    alertas = ObtenerAlertasParentales(unit_of_work).execute(30)

    tipos = {alerta["tipo_alerta"] for alerta in alertas}
    assert tipos == {"SOLICITUD_PENDIENTE", "LIMITE_PREVENTIVO"}
    assert alertas[0]["id_hijo"] == 20
    assert alertas[0]["nombre_hijo"] == "Ana López"
    assert any(alerta.get("id_solicitud") == 5 for alerta in alertas)
    assert any(
        alerta["periodo"] == "SEMANAL"
        and alerta["porcentaje_usado"] == Decimal("90.0")
        for alerta in alertas
    )


def test_limite_superado_genera_alerta_critica():
    unit_of_work = construir_uow(
        solicitudes=[],
        consumos=[Decimal("120000"), Decimal("210000")],
    )

    alertas = ObtenerAlertasParentales(unit_of_work).execute(30, 20)

    assert len(alertas) == 2
    assert {alerta["tipo_alerta"] for alerta in alertas} == {
        "LIMITE_SUPERADO",
    }


def test_sin_permiso_no_devuelve_alertas_agregadas():
    unit_of_work = construir_uow(permitido=False)

    assert ObtenerAlertasParentales(unit_of_work).execute(30) == []


def test_sin_permiso_falla_al_consultar_un_hijo():
    unit_of_work = construir_uow(permitido=False)

    with pytest.raises(SolicitudGastoNoAutorizada):
        ObtenerAlertasParentales(unit_of_work).execute(30, 20)


def test_hijo_sin_vinculo_falla():
    unit_of_work = construir_uow(vinculo=None)
    unit_of_work.parentales.obtener_vinculo.return_value = None

    with pytest.raises(VinculacionNoEncontrada):
        ObtenerAlertasParentales(unit_of_work).execute(30, 20)


def test_sin_solicitudes_ni_limite_no_genera_alertas():
    unit_of_work = construir_uow(solicitudes=[], limite=None)
    unit_of_work.limites_parentales.obtener_activo_por_dependiente.return_value = None

    assert ObtenerAlertasParentales(unit_of_work).execute(30, 20) == []
