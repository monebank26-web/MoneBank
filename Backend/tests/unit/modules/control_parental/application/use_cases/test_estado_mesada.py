from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.modules.control_parental.application.use_cases.gestionar_mesada import (
    GestionarMesada,
)
from app.modules.control_parental.application.use_cases.obtener_mesada import (
    ObtenerMesada,
)


def crear_repository(estado_mesada="ACTIVA", tiene_permiso=True):
    repository = Mock()
    repository.obtener_vinculo_activo.return_value = SimpleNamespace(id_control=11)
    repository.permiso_activo.return_value = tiene_permiso
    repository.obtener_por_control.return_value = SimpleNamespace(
        id_mesada=3,
        estado=estado_mesada,
    )
    return repository


def test_pausar_mesada_activa():
    repository = crear_repository()

    resultado = GestionarMesada(repository).cambiar_estado(1, 2, "PAUSADA")

    assert resultado.estado == "PAUSADA"
    repository.obtener_por_control.assert_called_once_with(11)
    repository.guardar.assert_called_once()


def test_reactivar_mesada_pausada():
    repository = crear_repository("PAUSADA")

    resultado = GestionarMesada(repository).cambiar_estado(1, 2, "ACTIVA")

    assert resultado.estado == "ACTIVA"
    repository.guardar.assert_called_once()


def test_no_permite_reactivar_mesada_cancelada():
    repository = crear_repository("CANCELADA")

    with pytest.raises(ValueError, match="No se puede cambiar el estado"):
        GestionarMesada(repository).cambiar_estado(1, 2, "ACTIVA")

    repository.guardar.assert_not_called()


def test_no_permite_cambiar_a_estado_no_gestionable():
    repository = crear_repository()

    with pytest.raises(ValueError, match="Solo se puede pausar o reactivar"):
        GestionarMesada(repository).cambiar_estado(1, 2, "FINALIZADA")

    repository.guardar.assert_not_called()


def test_cambiar_estado_valida_permiso():
    repository = crear_repository(tiene_permiso=False)

    with pytest.raises(PermissionError):
        GestionarMesada(repository).cambiar_estado(1, 2, "PAUSADA")

    repository.guardar.assert_not_called()


def test_cambiar_estado_valida_existencia_de_mesada():
    repository = crear_repository()
    repository.obtener_por_control.return_value = None

    with pytest.raises(ValueError, match="No existe una mesada"):
        GestionarMesada(repository).cambiar_estado(1, 2, "PAUSADA")

    repository.guardar.assert_not_called()


def test_obtener_mesada_devuelve_mesada_pausada():
    repository = crear_repository("PAUSADA")

    resultado = ObtenerMesada(repository).execute(1, 2)

    assert resultado.estado == "PAUSADA"
    repository.obtener_por_control.assert_called_once_with(11)
