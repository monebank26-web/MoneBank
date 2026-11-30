from types import SimpleNamespace
from unittest.mock import Mock
from datetime import date

import pytest

from app.core.config.settings import settings
from app.core.security.JwtManager import JwtManager
from app.core.security.PasswordHasher import PasswordHasher
from app.modules.auth.application.use_cases.login_usuario import LoginUsuarioUseCase
from app.shared.constants.codigos_error import CODIGO_CUENTA_INACTIVA
from app.shared.exceptions.auth_errors import (
    AccountLockedException,
    CuentaInactivaException,
    InvalidCredentialsException,
)


def crear_usuario():
    return SimpleNamespace(
        id_usuario=1,
        correo="usuario@test.com",
        id_rol=2,
        id_tipo_usuario=3,
        nombres="Juan",
        apellidos="Pérez",
        contrasena=PasswordHasher.hash("password123"),
        estado="Activo",
        fecha_creacion=date.today(),

    )


def test_login_exitoso():

    
    # Arrange
    repository = Mock()
    repository.login.return_value = crear_usuario()
    repository.is_locked.return_value = False

    use_case = LoginUsuarioUseCase(repository)

    # Act
    resultado = use_case.execute("usuario@test.com", "password123")

    # Assert
    assert resultado["token_type"] == "bearer"
    assert resultado["expires_in"] == settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    assert resultado["usuario_id"] == 1
    assert resultado["id_rol"] == 2
    assert resultado["id_tipo_usuario"] == 3
    assert resultado["nombres"] == "Juan"
    assert resultado["apellidos"] == "Pérez"
    assert resultado["correo"] == "usuario@test.com"

    payload = JwtManager.decode_token(resultado["access_token"])
    assert payload["sub"] == "1"
    assert payload["correo"] == "usuario@test.com"
    assert payload["id_rol"] == 2

    repository.reset_failed_attempts.assert_called_once_with(1)


def test_login_usuario_no_existe():
    # Arrange
    repository = Mock()
    repository.login.return_value = None

    use_case = LoginUsuarioUseCase(repository)

    # Act & Assert
    with pytest.raises(InvalidCredentialsException):
        use_case.execute("no@existe.com", "password123")

    repository.register_failed_attempt.assert_not_called()


def test_login_contrasena_incorrecta():
    # Arrange
    repository = Mock()
    repository.login.return_value = crear_usuario()
    repository.is_locked.return_value = False

    use_case = LoginUsuarioUseCase(repository)

    # Act & Assert
    with pytest.raises(InvalidCredentialsException):
        use_case.execute("usuario@test.com", "contrasena-incorrecta")

    repository.register_failed_attempt.assert_called_once_with(1)


def test_login_cuenta_bloqueada():
    # Arrange
    repository = Mock()
    repository.login.return_value = crear_usuario()
    repository.is_locked.return_value = True

    use_case = LoginUsuarioUseCase(repository)

    # Act & Assert
    with pytest.raises(AccountLockedException):
        use_case.execute("usuario@test.com", "password123")

    repository.register_failed_attempt.assert_not_called()


def test_login_cuenta_bloqueada_por_el_administrador():
    # Arrange
    usuario = crear_usuario()
    usuario.estado = "BLOQUEADO"
    repository = Mock()
    repository.login.return_value = usuario
    repository.is_locked.return_value = False

    use_case = LoginUsuarioUseCase(repository)

    # Act & Assert
    with pytest.raises(AccountLockedException):
        use_case.execute("usuario@test.com", "password123")

    repository.register_failed_attempt.assert_not_called()


def test_login_cuenta_inactiva():
    # Arrange
    usuario = crear_usuario()
    usuario.estado = "INACTIVO"
    repository = Mock()
    repository.login.return_value = usuario
    repository.is_locked.return_value = False

    use_case = LoginUsuarioUseCase(repository)

    # Act & Assert
    with pytest.raises(CuentaInactivaException) as exc:
        use_case.execute("usuario@test.com", "password123")

    assert exc.value.code == CODIGO_CUENTA_INACTIVA
    repository.register_failed_attempt.assert_not_called()


def test_login_normaliza_el_estado_del_usuario():
    # Arrange
    usuario = crear_usuario()
    usuario.estado = " bloqueado "
    repository = Mock()
    repository.login.return_value = usuario
    repository.is_locked.return_value = False

    use_case = LoginUsuarioUseCase(repository)

    # Act & Assert
    with pytest.raises(AccountLockedException):
        use_case.execute("usuario@test.com", "password123")
