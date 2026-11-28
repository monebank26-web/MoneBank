from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.core.security import auth
from app.core.security.roles import HIJO, INDEPENDIENTE, PADRE


def test_require_tipo_usuario_permite_tipo_valido():
    depender = auth.require_tipo_usuario(PADRE)

    resultado = depender(SimpleNamespace(id_tipo_usuario=PADRE))

    assert resultado.id_tipo_usuario == PADRE


def test_require_tipo_usuario_rechaza_tipo_no_permitido():
    depender = auth.require_tipo_usuario(HIJO)

    with pytest.raises(HTTPException) as exc:
        depender(SimpleNamespace(id_tipo_usuario=INDEPENDIENTE))

    assert exc.value.status_code == 403
