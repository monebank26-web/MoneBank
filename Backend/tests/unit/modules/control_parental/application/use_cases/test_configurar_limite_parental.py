from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.modules.control_parental.application.use_cases.configurar_limite_parental import (
    ConfigurarLimiteParental,
)
from app.modules.control_parental.application.use_cases.obtener_limite_parental import (
    ObtenerLimiteParental,
)
from app.shared.exceptions.control_parental_errors import (
    LimiteParentalInvalido,
    VinculacionNoEncontrada,
)


DATOS = {
    "limite_semanal": Decimal("100000"),
    "limite_mensual": Decimal("400000"),
    "accion_exceso": "REQUIERE_APROBACION",
    "estado": "ACTIVO",
}


def construir_uow(vinculo=None):
    unit_of_work = Mock()
    unit_of_work.usuarios.get_by_id.return_value = SimpleNamespace(
        id_usuario=30,
        id_tipo_usuario=1,
    )
    unit_of_work.parentales.obtener_vinculo.return_value = (
        SimpleNamespace(
            id_control=10,
            id_usuario_parental=30,
            id_usuario_dependiente=20,
        )
        if vinculo is None
        else vinculo
    )
    unit_of_work.limites_parentales.obtener_por_control.return_value = None
    unit_of_work.limites_parentales.guardar.side_effect = lambda limite: limite
    unit_of_work.limites_parentales.actualizar.side_effect = lambda limite: limite
    return unit_of_work


def test_configurar_limite_crea_configuracion_para_el_vinculo():
    unit_of_work = construir_uow()

    limite = ConfigurarLimiteParental(unit_of_work).execute(30, 20, DATOS)

    assert limite.id_control == 10
    assert limite.id_usuario_dependiente == 20
    assert limite.id_usuario_parental == 30
    assert limite.accion_exceso == "REQUIERE_APROBACION"
    unit_of_work.limites_parentales.guardar.assert_called_once()


def test_configurar_limite_actualiza_configuracion_existente():
    unit_of_work = construir_uow()
    existente = SimpleNamespace(id_limite=8)
    unit_of_work.limites_parentales.obtener_por_control.return_value = existente

    limite = ConfigurarLimiteParental(unit_of_work).execute(30, 20, DATOS)

    assert limite.id_limite == 8
    unit_of_work.limites_parentales.guardar.assert_not_called()
    unit_of_work.limites_parentales.actualizar.assert_called_once()


def test_configurar_limite_rechaza_montos_invalidos():
    unit_of_work = construir_uow()
    datos = {**DATOS, "limite_semanal": Decimal("500000")}

    with pytest.raises(LimiteParentalInvalido):
        ConfigurarLimiteParental(unit_of_work).execute(30, 20, datos)

    unit_of_work.limites_parentales.guardar.assert_not_called()


def test_configurar_limite_sin_vinculo_falla():
    unit_of_work = construir_uow(vinculo=False)

    with pytest.raises(VinculacionNoEncontrada):
        ConfigurarLimiteParental(unit_of_work).execute(30, 20, DATOS)


def test_obtener_limite_devuelve_configuracion_del_vinculo():
    unit_of_work = construir_uow()
    esperado = SimpleNamespace(id_limite=8)
    unit_of_work.limites_parentales.obtener_por_control.return_value = esperado

    resultado = ObtenerLimiteParental(unit_of_work).execute(30, 20)

    assert resultado is esperado
    unit_of_work.limites_parentales.obtener_por_control.assert_called_once_with(10)
