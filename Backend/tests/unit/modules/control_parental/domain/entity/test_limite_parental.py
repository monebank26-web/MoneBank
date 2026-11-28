from datetime import date
from decimal import Decimal

import pytest

from app.modules.control_parental.domain.entity.limite_parental import (
    ACCION_BLOQUEAR,
    ACCION_REQUIERE_APROBACION,
    ESTADO_ACTIVO,
    LimiteParental,
)


def construir_limite(**cambios):
    datos = {
        "id_limite": 1,
        "id_control": 10,
        "id_usuario_dependiente": 20,
        "id_usuario_parental": 30,
        "limite_semanal": Decimal("100000"),
        "limite_mensual": Decimal("400000"),
        "accion_exceso": ACCION_BLOQUEAR,
        "estado": ESTADO_ACTIVO,
    }
    datos.update(cambios)
    return LimiteParental(**datos)


def test_limite_valido():
    limite = construir_limite().validar()

    assert limite.limite_semanal == Decimal("100000")
    assert limite.limite_mensual == Decimal("400000")
    assert limite.esta_activo()


def test_limite_semanal_debe_ser_mayor_que_cero():
    with pytest.raises(ValueError, match="semanal"):
        construir_limite(limite_semanal=Decimal("0")).validar()


def test_limite_mensual_debe_ser_mayor_que_cero():
    with pytest.raises(ValueError, match="mensual"):
        construir_limite(limite_mensual=Decimal("-1")).validar()


def test_limite_semanal_no_puede_superar_al_mensual():
    with pytest.raises(ValueError, match="semanal no puede ser mayor"):
        construir_limite(
            limite_semanal=Decimal("500000"),
            limite_mensual=Decimal("400000"),
        ).validar()


def test_accion_exceso_invalida():
    with pytest.raises(ValueError, match="acción"):
        construir_limite(accion_exceso="IGNORAR").validar()


def test_estado_invalido():
    with pytest.raises(ValueError, match="estado"):
        construir_limite(estado="PENDIENTE").validar()


def test_accion_requiere_aprobacion_es_valida():
    limite = construir_limite(
        accion_exceso=ACCION_REQUIERE_APROBACION
    ).validar()

    assert limite.accion_exceso == ACCION_REQUIERE_APROBACION


def test_rango_semanal_es_lunes_a_domingo():
    inicio, fin = LimiteParental.rango_semanal(date(2026, 11, 27))

    assert inicio == date(2026, 11, 23)
    assert fin == date(2026, 11, 27)


def test_rango_mensual_inicia_el_primero_del_mes():
    inicio, fin = LimiteParental.rango_mensual(date(2026, 11, 27))

    assert inicio == date(2026, 11, 1)
    assert fin == date(2026, 11, 27)


def test_excede_cuando_el_consumo_supera_algun_limite():
    limite = construir_limite().validar()

    assert limite.excede(Decimal("99999"), Decimal("399999")) is False
    assert limite.excede(Decimal("100001"), Decimal("100000")) is True
    assert limite.excede(Decimal("100000"), Decimal("400001")) is True
