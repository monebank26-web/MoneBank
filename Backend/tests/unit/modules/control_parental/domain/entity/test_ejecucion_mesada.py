from datetime import date

import pytest

from app.modules.control_parental.domain.entity.ejecucion_mesada import (
    EjecucionMesada,
)


def test_periodo_diario_usa_fecha_exacta():
    assert EjecucionMesada.periodo(date(2026, 11, 27), "DIARIA") == "2026-11-27"


def test_periodo_semanal_usa_semana_iso():
    assert EjecucionMesada.periodo(date(2026, 11, 27), "SEMANAL") == "2026-S48"


def test_periodo_quincenal_separa_quincenas():
    assert EjecucionMesada.periodo(date(2026, 11, 5), "QUINCENAL") == "2026-11-Q1"
    assert EjecucionMesada.periodo(date(2026, 11, 20), "QUINCENAL") == "2026-11-Q2"


def test_periodo_mensual_usa_anio_y_mes():
    assert EjecucionMesada.periodo(date(2026, 11, 20), "MENSUAL") == "2026-11"


def test_periodo_rechaza_frecuencia_invalida():
    with pytest.raises(ValueError):
        EjecucionMesada.periodo(date(2026, 11, 27), "ANUAL")
