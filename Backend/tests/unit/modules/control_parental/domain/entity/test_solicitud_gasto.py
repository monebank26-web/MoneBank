from decimal import Decimal

import pytest

from app.modules.control_parental.domain.entity.solicitud_gasto import (
    ESTADO_APROBADA,
    ESTADO_CANCELADA,
    ESTADO_PENDIENTE,
    ESTADO_RECHAZADA,
    SolicitudGasto,
)


def construir_solicitud(**cambios):
    datos = {
        "id_solicitud": 1,
        "id_control": 10,
        "id_usuario_dependiente": 20,
        "id_usuario_parental": 30,
        "id_cuenta": 40,
        "monto": Decimal("50000"),
        "id_categoria": 3,
        "descripcion": "Mercado",
        "estado": ESTADO_PENDIENTE,
    }
    datos.update(cambios)
    return SolicitudGasto(**datos)


def test_solicitud_valida():
    solicitud = construir_solicitud().validar()

    assert solicitud.esta_pendiente()
    assert solicitud.pertenece_al_dependiente(20)
    assert solicitud.pertenece_al_padre(30)


def test_monto_debe_ser_mayor_que_cero():
    with pytest.raises(ValueError, match="mayor que cero"):
        construir_solicitud(monto=Decimal("0")).validar()


def test_estado_invalido():
    with pytest.raises(ValueError, match="estado"):
        construir_solicitud(estado="OTRO").validar()


def test_rechazada_no_requiere_motivo():
    solicitud = construir_solicitud(estado=ESTADO_RECHAZADA).validar()

    assert solicitud.motivo_rechazo is None


def test_aprobar_registra_transaccion_y_fecha():
    solicitud = construir_solicitud().aprobar(99)

    assert solicitud.estado == ESTADO_APROBADA
    assert solicitud.id_transaccion == 99
    assert solicitud.fecha_decision is not None


def test_rechazar_registra_fecha_y_sin_motivo():
    solicitud = construir_solicitud().rechazar()

    assert solicitud.estado == ESTADO_RECHAZADA
    assert solicitud.motivo_rechazo is None
    assert solicitud.fecha_decision is not None


def test_no_se_puede_aprobar_solicitud_ya_decidida():
    solicitud = construir_solicitud().aprobar(99)

    with pytest.raises(ValueError, match="pendiente"):
        solicitud.aprobar(100)


def test_cancelar_solicitud():
    solicitud = construir_solicitud().cancelar()

    assert solicitud.estado == ESTADO_CANCELADA
    assert solicitud.fecha_decision is not None
