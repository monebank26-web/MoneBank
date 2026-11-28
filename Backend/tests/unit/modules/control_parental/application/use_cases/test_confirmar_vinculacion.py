from datetime import datetime, timedelta, timezone
from unittest.mock import Mock

import pytest

from app.modules.control_parental.application.use_cases._servicios import hash_codigo
from app.modules.control_parental.application.use_cases.confirmar_vinculacion import (
    ConfirmarVinculacionUseCase,
)
from app.modules.control_parental.domain.entity.solicitud_control_parental import (
    SolicitudControlParental,
)
from app.core.security.roles import HIJO, INDEPENDIENTE, PADRE
from app.shared.exceptions.control_parental_errors import (
    CodigoInvalido,
    VinculacionNoAutorizada,
)


def crear_solicitud():
    return SolicitudControlParental(
        id_solicitud=1,
        id_usuario_solicitante=10,
        id_usuario_destino=20,
        tipo_operacion=SolicitudControlParental.OPERACION_VINCULAR,
        token_hash=hash_codigo("123456"),
        fecha_expiracion=datetime.now(timezone.utc) + timedelta(minutes=15),
        correo_confirmacion="hijo@correo.com",
        id_control=5,
    )


def crear_repository(solicitud=None):
    repository = Mock()
    repository.buscar_solicitud_vigente.return_value = solicitud
    repository.buscar_solicitud_pendiente_por_solicitante.return_value = solicitud
    repository.buscar_vinculacion_activa.return_value = None
    repository.guardar_vinculacion.return_value = {"id_control": 5}
    return repository


def crear_uow():
    return Mock()


def test_confirmar_vinculacion_valida_tipo_padre():
    repository = crear_repository(crear_solicitud())
    unit_of_work = crear_uow()

    with pytest.raises(VinculacionNoAutorizada):
        ConfirmarVinculacionUseCase(repository, unit_of_work).execute(
            10,
            "123456",
            HIJO,
        )

    repository.buscar_solicitud_vigente.assert_not_called()
    unit_of_work.usuarios.update.assert_not_called()


def test_confirmar_vinculacion_permite_cuenta_independiente():
    repository = crear_repository(crear_solicitud())
    unit_of_work = crear_uow()

    ConfirmarVinculacionUseCase(repository, unit_of_work).execute(
        10,
        "123456",
        INDEPENDIENTE,
    )

    repository.guardar_vinculacion.assert_called_once()


def test_confirmar_vinculacion_actualiza_tipos_de_ambas_cuentas():
    repository = crear_repository(crear_solicitud())
    unit_of_work = crear_uow()

    ConfirmarVinculacionUseCase(repository, unit_of_work).execute(
        10,
        "123456",
        INDEPENDIENTE,
    )

    assert unit_of_work.usuarios.update.call_count == 2
    unit_of_work.usuarios.update.assert_any_call(
        10,
        {"id_tipo_usuario": PADRE},
    )
    unit_of_work.usuarios.update.assert_any_call(
        20,
        {"id_tipo_usuario": HIJO},
    )


def test_confirmar_vinculacion_registra_intento_con_codigo_incorrecto():
    solicitud = crear_solicitud()
    repository = crear_repository(None)
    repository.buscar_solicitud_pendiente_por_solicitante.return_value = solicitud
    unit_of_work = crear_uow()

    with pytest.raises(CodigoInvalido):
        ConfirmarVinculacionUseCase(repository, unit_of_work).execute(
            10,
            "000000",
            PADRE,
        )

    assert solicitud.intentos_fallidos == 1
    repository.actualizar_solicitud.assert_called_once_with(solicitud)
    repository.guardar_vinculacion.assert_not_called()
    unit_of_work.usuarios.update.assert_not_called()
