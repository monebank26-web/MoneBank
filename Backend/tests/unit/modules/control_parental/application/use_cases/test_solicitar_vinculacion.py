from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.core.security.roles import HIJO, INDEPENDIENTE, PADRE
from app.modules.control_parental.application.use_cases.solicitar_vinculacion import (
    SolicitarVinculacionUseCase,
)
from app.shared.exceptions.control_parental_errors import (
    VinculacionNoAutorizada,
)


def construir_repository(tipo_hijo=HIJO):
    repository = Mock()
    repository.buscar_usuario_por_correo.return_value = SimpleNamespace(
        id_usuario=20,
        id_tipo_usuario=tipo_hijo,
        correo="hijo@correo.com",
    )
    repository.buscar_vinculacion_activa.return_value = None
    repository.crear_solicitud.side_effect = lambda solicitud: solicitud
    return repository


def construir_email_service():
    email_service = Mock()
    email_service.send_parental_code.return_value = True
    return email_service


@pytest.mark.parametrize("tipo_padre", [PADRE, INDEPENDIENTE])
@pytest.mark.parametrize("tipo_destino", [HIJO, INDEPENDIENTE])
def test_solicitar_vinculacion_permite_tipos_validos(tipo_padre, tipo_destino):
    repository = construir_repository(tipo_hijo=tipo_destino)
    email_service = construir_email_service()

    solicitud = SolicitarVinculacionUseCase(
        repository,
        email_service,
    ).execute(
        id_padre=10,
        correo_hijo="hijo@correo.com",
        nombre_hijo="Hijo",
        id_tipo_usuario_padre=tipo_padre,
    )

    assert solicitud.id_usuario_solicitante == 10
    assert solicitud.id_usuario_destino == 20
    repository.crear_solicitud.assert_called_once()
    email_service.send_parental_code.assert_called_once()


def test_solicitar_vinculacion_rechaza_cuenta_dependiente_como_padre():
    repository = construir_repository()
    email_service = construir_email_service()

    with pytest.raises(VinculacionNoAutorizada):
        SolicitarVinculacionUseCase(repository, email_service).execute(
            id_padre=10,
            correo_hijo="hijo@correo.com",
            nombre_hijo="Hijo",
            id_tipo_usuario_padre=HIJO,
        )

    repository.buscar_usuario_por_correo.assert_not_called()
    email_service.send_parental_code.assert_not_called()


def test_solicitar_vinculacion_rechaza_destino_padre():
    repository = construir_repository(tipo_hijo=PADRE)
    email_service = construir_email_service()

    with pytest.raises(VinculacionNoAutorizada):
        SolicitarVinculacionUseCase(repository, email_service).execute(
            id_padre=10,
            correo_hijo="hijo@correo.com",
            nombre_hijo="Hijo",
            id_tipo_usuario_padre=INDEPENDIENTE,
        )

    repository.crear_solicitud.assert_not_called()
    email_service.send_parental_code.assert_not_called()
