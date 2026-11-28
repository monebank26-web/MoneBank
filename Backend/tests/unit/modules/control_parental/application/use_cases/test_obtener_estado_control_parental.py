from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.core.security.roles import HIJO, INDEPENDIENTE, PADRE, ROL_ADMIN, ROL_USUARIO
from app.modules.control_parental.application.use_cases.obtener_estado_control_parental import (
    ESTADO_ADMINISTRADOR,
    ESTADO_HIJO,
    ESTADO_INDEPENDIENTE,
    ESTADO_PADRE,
    ObtenerEstadoControlParental,
)


def construir_repository(vinculaciones=None):
    repository = Mock()
    repository.listar_vinculaciones.return_value = vinculaciones or []
    return repository


def construir_usuario(
    id_usuario=7,
    id_tipo_usuario=INDEPENDIENTE,
    id_rol=ROL_USUARIO,
):
    return SimpleNamespace(
        id_usuario=id_usuario,
        id_tipo_usuario=id_tipo_usuario,
        id_rol=id_rol,
    )


def test_independiente_sin_vinculos_puede_ver_control_parental():
    resultado = ObtenerEstadoControlParental(
        construir_repository()
    ).execute(construir_usuario())

    assert resultado["estado"] == ESTADO_INDEPENDIENTE
    assert resultado["es_padre"] is False
    assert resultado["es_hijo"] is False
    assert resultado["puede_ver_control_parental"] is True


def test_padre_con_vinculo_activo_puede_ver_control_parental():
    vinculaciones = [{
        "id_control": 1,
        "id_usuario_parental": 7,
        "id_usuario_dependiente": 20,
    }]

    resultado = ObtenerEstadoControlParental(
        construir_repository(vinculaciones)
    ).execute(construir_usuario(id_tipo_usuario=PADRE))

    assert resultado["estado"] == ESTADO_PADRE
    assert resultado["es_padre"] is True
    assert resultado["es_hijo"] is False
    assert resultado["puede_ver_control_parental"] is True


def test_hijo_vinculado_no_puede_ver_control_parental():
    vinculaciones = [{
        "id_control": 1,
        "id_usuario_parental": 10,
        "id_usuario_dependiente": 7,
    }]

    resultado = ObtenerEstadoControlParental(
        construir_repository(vinculaciones)
    ).execute(construir_usuario(id_tipo_usuario=HIJO))

    assert resultado["estado"] == ESTADO_HIJO
    assert resultado["es_padre"] is False
    assert resultado["es_hijo"] is True
    assert resultado["puede_ver_control_parental"] is False


def test_vinculo_activo_prevalece_sobre_tipo_local_desactualizado():
    vinculaciones = [{
        "id_control": 1,
        "id_usuario_parental": 10,
        "id_usuario_dependiente": 7,
    }]

    resultado = ObtenerEstadoControlParental(
        construir_repository(vinculaciones)
    ).execute(construir_usuario(id_tipo_usuario=INDEPENDIENTE))

    assert resultado["estado"] == ESTADO_HIJO
    assert resultado["puede_ver_control_parental"] is False


def test_administrador_no_puede_ver_control_parental():
    resultado = ObtenerEstadoControlParental(
        construir_repository()
    ).execute(construir_usuario(id_rol=ROL_ADMIN))

    assert resultado["estado"] == ESTADO_ADMINISTRADOR
    assert resultado["puede_ver_control_parental"] is False
