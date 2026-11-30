from datetime import datetime, timedelta, timezone
from unittest.mock import Mock

import pytest

from app.modules.control_parental.application.use_cases._servicios import hash_codigo
from app.modules.control_parental.application.use_cases.confirmar_desvinculacion import (
    ConfirmarDesvinculacionUseCase,
)
from app.modules.control_parental.domain.entity.control_parental import (
    ControlParental,
)
from app.modules.control_parental.domain.entity.solicitud_control_parental import (
    SolicitudControlParental,
)
from app.core.security.roles import HIJO, INDEPENDIENTE
from app.shared.exceptions.control_parental_errors import (
    CodigoIntentosAgotados,
    CodigoInvalido,
    VinculacionNoAutorizada,
    VinculacionNoEncontrada,
)


def crear_solicitud(id_hijo=20, id_padre=10, id_control=5):
    return SolicitudControlParental(
        id_solicitud=1,
        id_usuario_solicitante=id_hijo,
        id_usuario_destino=id_padre,
        tipo_operacion=SolicitudControlParental.OPERACION_DESVINCULAR,
        token_hash=hash_codigo("123456"),
        fecha_expiracion=datetime.now(timezone.utc) + timedelta(minutes=15),
        correo_confirmacion="padre@correo.com",
        id_control=id_control,
    )


def crear_repository(solicitud=None, vinculacion=None, vinculaciones_restantes=None):
    repository = Mock()
    repository.buscar_solicitud_vigente.return_value = solicitud
    repository.buscar_vinculacion_activa.return_value = vinculacion
    repository.actualizar_solicitud.return_value = solicitud
    repository.actualizar_vinculacion.return_value = vinculacion
    repository.listar_vinculaciones.return_value = (
        vinculaciones_restantes or []
    )
    return repository


def test_confirmar_desvinculacion_limpia_control_parental():
    solicitud = crear_solicitud()
    vinculacion = ControlParental(5, 10, 20)
    repository = crear_repository(solicitud, vinculacion)
    unit_of_work = Mock()

    resultado = ConfirmarDesvinculacionUseCase(
        repository,
        unit_of_work,
    ).execute(20, "123456")

    assert resultado.estado == "FINALIZADO"
    assert solicitud.estado == "CONFIRMADA"
    repository.buscar_solicitud_vigente.assert_called_once_with(
        hash_codigo("123456"),
        SolicitudControlParental.OPERACION_DESVINCULAR,
    )
    repository.actualizar_solicitud.assert_called_once_with(solicitud)
    repository.actualizar_vinculacion.assert_called_once_with(vinculacion)
    unit_of_work.limites_parentales.desactivar_por_control.assert_called_once_with(5)
    unit_of_work.solicitudes_gasto.cancelar_pendientes_por_control.assert_called_once_with(5)
    unit_of_work.mesadas.cancelar_por_control.assert_called_once_with(5)


def test_confirmar_desvinculacion_rechaza_codigo_ajeno():
    solicitud = crear_solicitud(id_hijo=99)
    repository = crear_repository(solicitud, ControlParental(5, 10, 20))
    unit_of_work = Mock()

    with pytest.raises(CodigoInvalido):
        ConfirmarDesvinculacionUseCase(
            repository,
            unit_of_work,
        ).execute(20, "123456")

    repository.actualizar_solicitud.assert_called_once()
    repository.actualizar_vinculacion.assert_not_called()
    unit_of_work.limites_parentales.desactivar_por_control.assert_not_called()


def test_confirmar_desvinculacion_rechaza_sin_vinculacion():
    solicitud = crear_solicitud()
    repository = crear_repository(solicitud, None)
    unit_of_work = Mock()

    with pytest.raises(VinculacionNoEncontrada):
        ConfirmarDesvinculacionUseCase(
            repository,
            unit_of_work,
        ).execute(20, "123456")

    repository.actualizar_solicitud.assert_not_called()
    repository.actualizar_vinculacion.assert_not_called()
    unit_of_work.limites_parentales.desactivar_por_control.assert_not_called()


def test_confirmar_desvinculacion_registra_intento_con_codigo_incorrecto():
    solicitud = crear_solicitud()
    repository = crear_repository(None, ControlParental(5, 10, 20))
    repository.buscar_solicitud_pendiente_por_solicitante.return_value = solicitud
    unit_of_work = Mock()

    with pytest.raises(CodigoInvalido):
        ConfirmarDesvinculacionUseCase(
            repository,
            unit_of_work,
        ).execute(20, "000000")

    assert solicitud.intentos_fallidos == 1
    repository.actualizar_solicitud.assert_called_once_with(solicitud)
    unit_of_work.limites_parentales.desactivar_por_control.assert_not_called()


def test_confirmar_desvinculacion_agota_intentos():
    solicitud = crear_solicitud()
    solicitud.intentos_fallidos = 4
    repository = crear_repository(None, ControlParental(5, 10, 20))
    repository.buscar_solicitud_pendiente_por_solicitante.return_value = solicitud
    unit_of_work = Mock()

    with pytest.raises(CodigoIntentosAgotados):
        ConfirmarDesvinculacionUseCase(
            repository,
            unit_of_work,
        ).execute(20, "000000")

    assert solicitud.intentos_fallidos == 5
    repository.actualizar_solicitud.assert_called_once_with(solicitud)
    unit_of_work.limites_parentales.desactivar_por_control.assert_not_called()


def test_confirmar_desvinculacion_rechaza_tipo_no_dependiente():
    repository = crear_repository(
        crear_solicitud(),
        ControlParental(5, 10, 20),
    )
    unit_of_work = Mock()

    with pytest.raises(VinculacionNoAutorizada):
        ConfirmarDesvinculacionUseCase(
            repository,
            unit_of_work,
        ).execute(20, "123456", INDEPENDIENTE)

    repository.buscar_solicitud_vigente.assert_not_called()
    unit_of_work.usuarios.update.assert_not_called()


def test_confirmar_desvinculacion_ultimo_vinculo_devuelve_a_independientes():
    solicitud = crear_solicitud()
    vinculacion = ControlParental(5, 10, 20)
    repository = crear_repository(solicitud, vinculacion)
    unit_of_work = Mock()

    ConfirmarDesvinculacionUseCase(repository, unit_of_work).execute(
        20,
        "123456",
        HIJO,
    )

    assert unit_of_work.usuarios.update.call_count == 2
    unit_of_work.usuarios.update.assert_any_call(
        20,
        {"id_tipo_usuario": INDEPENDIENTE},
    )
    unit_of_work.usuarios.update.assert_any_call(
        10,
        {"id_tipo_usuario": INDEPENDIENTE},
    )


def test_confirmar_desvinculacion_con_otros_hijos_mantiene_al_padre():
    solicitud = crear_solicitud()
    vinculacion = ControlParental(5, 10, 20)
    otro_vinculo = {
        "id_control": 6,
        "id_usuario_parental": 10,
        "id_usuario_dependiente": 21,
    }
    repository = crear_repository(
        solicitud,
        vinculacion,
        vinculaciones_restantes=[otro_vinculo],
    )
    unit_of_work = Mock()

    ConfirmarDesvinculacionUseCase(repository, unit_of_work).execute(
        20,
        "123456",
        HIJO,
    )

    unit_of_work.usuarios.update.assert_called_once_with(
        20,
        {"id_tipo_usuario": INDEPENDIENTE},
    )
