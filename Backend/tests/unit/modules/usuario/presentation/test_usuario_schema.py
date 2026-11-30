import pytest
from pydantic import ValidationError

from app.modules.usuario.presentation.schema.usuario_schema import (
    BloqueoUsuarioRequest,
    UsuarioCreate,
)
from app.shared.constants.motivo_bloqueo import DESCRIPCION_MOTIVO_BLOQUEO


def test_bloqueo_request_recorta_los_espacios_del_motivo():
    assert BloqueoUsuarioRequest(motivo="  Fraude  ").motivo == "Fraude"


def test_bloqueo_request_permite_el_motivo_ausente():
    assert BloqueoUsuarioRequest().motivo is None


def test_bloqueo_request_acepta_255_caracteres():
    assert len(BloqueoUsuarioRequest(motivo="x" * 255).motivo) == 255


def test_bloqueo_request_rechaza_256_caracteres():
    with pytest.raises(ValidationError):
        BloqueoUsuarioRequest(motivo="x" * 256)


def test_bloqueo_request_documenta_la_restriccion_del_motivo():
    descripcion = BloqueoUsuarioRequest.model_fields["motivo"].description

    assert descripcion == DESCRIPCION_MOTIVO_BLOQUEO
    assert "Obligatorio" in descripcion
    assert "Mínimo 5 caracteres" in descripcion
    assert "máximo 255" in descripcion


def datos_registro(**extras):
    return {
        "nombres": "Ana",
        "apellidos": "López",
        "correo": "ana@test.com",
        "contrasena": "Password1!",
        **extras,
    }


def test_usuario_create_acepta_registro_independiente_por_defecto():
    usuario = UsuarioCreate(**datos_registro())

    assert usuario.id_tipo_usuario is None
    assert usuario.es_menor is False
    assert usuario.consentimiento_tutor is False


def test_usuario_create_acepta_cuenta_dependiente_con_consentimiento():
    usuario = UsuarioCreate(
        **datos_registro(
            id_tipo_usuario=2,
            es_menor=True,
            consentimiento_tutor=True,
        )
    )

    assert usuario.id_tipo_usuario == 2
    assert usuario.es_menor is True


def test_usuario_create_rechaza_cuenta_dependiente_sin_consentimiento():
    with pytest.raises(ValidationError):
        UsuarioCreate(**datos_registro(id_tipo_usuario=2))


def test_usuario_create_rechaza_menor_como_padre():
    with pytest.raises(ValidationError):
        UsuarioCreate(
            **datos_registro(
                id_tipo_usuario=1,
                es_menor=True,
                consentimiento_tutor=True,
            )
        )


def test_usuario_create_rechaza_tipo_de_usuario_invalido():
    with pytest.raises(ValidationError):
        UsuarioCreate(**datos_registro(id_tipo_usuario=9))
