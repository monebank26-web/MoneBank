from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.modules.control_parental.application.use_cases.dashboard_parental import (
    AccesoParentalNoAutorizado,
    ListarHijosParentales,
    ObtenerResumenHijo,
)


def crear_permisos(**valores):
    return [
        SimpleNamespace(nombre_permiso=nombre, permitido=permitido)
        for nombre, permitido in valores.items()
    ]


def test_listar_hijos_oculta_datos_sin_permisos():
    repository = Mock()
    repository.listar_hijos.return_value = [
        {
            "id_control": 5,
            "id_usuario": 20,
            "nombres": "Ana",
            "apellidos": "Perez",
            "correo": "ana@correo.com",
            "saldo": 100000,
            "estado_cuenta": "ACTIVA",
            "permiso_monitoreo": True,
        }
    ]
    repository.listar_permisos.return_value = crear_permisos(
        CONSULTAR_PERFIL=False,
        CONSULTAR_SALDO=False,
    )

    resultado = ListarHijosParentales(repository).execute(10)

    assert resultado[0]["nombres"] == ""
    assert resultado[0]["apellidos"] == ""
    assert resultado[0]["correo"] == ""
    assert resultado[0]["saldo"] == 0
    assert resultado[0]["estado_cuenta"] == "RESTRINGIDO"


def test_resumen_hijo_exige_permiso_de_perfil():
    repository = Mock()
    repository.obtener_vinculo.return_value = SimpleNamespace(id_control=5)
    repository.listar_permisos.return_value = crear_permisos(
        CONSULTAR_PERFIL=False,
        CONSULTAR_SALDO=True,
    )

    with pytest.raises(AccesoParentalNoAutorizado):
        ObtenerResumenHijo(repository).execute(10, 20)

    repository.obtener_resumen_hijo.assert_not_called()
