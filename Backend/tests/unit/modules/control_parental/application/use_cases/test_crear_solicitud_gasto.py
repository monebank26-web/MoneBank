from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.modules.control_parental.application.use_cases.crear_solicitud_gasto import (
    CrearSolicitudGasto,
)
from app.modules.control_parental.domain.entity.solicitud_gasto import SolicitudGasto
from app.shared.exceptions.common import (
    CategoriaInvalida,
    CuentaNoPerteneceAlUsuario,
)
from app.shared.exceptions.control_parental_errors import (
    SolicitudGastoNoAutorizada,
    VinculacionNoEncontrada,
)


def datos_validos():
    return {
        "monto": Decimal("50000"),
        "id_cuenta": 40,
        "id_categoria": 3,
        "descripcion": "Mercado",
    }


def construir_uow(id_tipo_padre=1):
    unit_of_work = Mock()
    unit_of_work.usuarios.get_by_id.side_effect = lambda id_usuario: (
        SimpleNamespace(
            id_usuario=id_usuario,
            id_tipo_usuario=2 if id_usuario == 20 else id_tipo_padre,
        )
    )
    vinculo = SimpleNamespace(
        id_control=10,
        id_usuario_parental=30,
        id_usuario_dependiente=20,
        estado="ACTIVO",
    )
    unit_of_work.parentales.obtener_vinculo_activo_por_dependiente.return_value = (
        vinculo
    )
    unit_of_work.parentales.obtener_vinculo.return_value = vinculo
    unit_of_work.cuentas.get_cuenta_por_id.return_value = SimpleNamespace(
        id_usuario=20,
        estado="ACTIVA",
    )
    unit_of_work.transacciones.existe_categoria.return_value = True
    return unit_of_work, vinculo


def test_crear_solicitud_deriva_padre_y_no_descuenta_saldo():
    unit_of_work, vinculo = construir_uow()
    unit_of_work.solicitudes_gasto.crear.side_effect = lambda solicitud: solicitud

    resultado = CrearSolicitudGasto(unit_of_work).execute(20, datos_validos())

    unit_of_work.parentales.obtener_vinculo_activo_por_dependiente.assert_called_once_with(
        20
    )
    assert resultado.id_control == vinculo.id_control
    assert resultado.id_usuario_parental == 30
    assert resultado.id_usuario_dependiente == 20
    assert resultado.id_cuenta == 40
    assert resultado.estado == "PENDIENTE"
    assert resultado.id_transaccion is None
    unit_of_work.transacciones.create.assert_not_called()
    unit_of_work.cuentas.actualizar_saldo.assert_not_called()


def test_crear_solicitud_sin_vinculo_activo_falla():
    unit_of_work, _ = construir_uow()
    unit_of_work.parentales.obtener_vinculo_activo_por_dependiente.return_value = None

    with pytest.raises(VinculacionNoEncontrada):
        CrearSolicitudGasto(unit_of_work).execute(20, datos_validos())


def test_crear_solicitud_con_cuenta_ajena_falla():
    unit_of_work, _ = construir_uow()
    unit_of_work.cuentas.get_cuenta_por_id.return_value = SimpleNamespace(
        id_usuario=99,
        estado="ACTIVA",
    )

    with pytest.raises(CuentaNoPerteneceAlUsuario):
        CrearSolicitudGasto(unit_of_work).execute(20, datos_validos())


def test_crear_solicitud_con_categoria_inexistente_falla():
    unit_of_work, _ = construir_uow()
    unit_of_work.transacciones.existe_categoria.return_value = False

    with pytest.raises(CategoriaInvalida):
        CrearSolicitudGasto(unit_of_work).execute(20, datos_validos())


def test_crear_solicitud_con_padre_de_tipo_invalido_falla():
    unit_of_work, _ = construir_uow(id_tipo_padre=2)

    with pytest.raises(SolicitudGastoNoAutorizada):
        CrearSolicitudGasto(unit_of_work).execute(20, datos_validos())


def construir_solicitud(id_control=10, id_padre=30, id_dependiente=20):
    return SolicitudGasto(
        id_solicitud=1,
        id_control=id_control,
        id_usuario_dependiente=id_dependiente,
        id_usuario_parental=id_padre,
        id_cuenta=40,
        monto=Decimal("50000"),
    )
