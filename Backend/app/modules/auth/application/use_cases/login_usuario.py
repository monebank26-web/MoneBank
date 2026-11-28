from app.core.security.JwtManager import JwtManager
from app.core.security.PasswordHasher import PasswordHasher
from app.core.config.settings import settings
from app.shared.constants.estados import es_bloqueado, es_inactivo
from app.shared.exceptions.auth_errors import (
    AccountLockedException,
    CuentaInactivaException,
    InvalidCredentialsException,
)

class LoginUsuarioUseCase:

    def __init__(self, repository):
        self.repository = repository

    def execute(self, correo, contrasena):

        usuario = self.repository.login(correo)

        if not usuario:
            raise InvalidCredentialsException()

        if es_bloqueado(usuario.estado):
            raise AccountLockedException("Cuenta bloqueada por el administrador")

        if es_inactivo(usuario.estado):
            raise CuentaInactivaException()

        if self.repository.is_locked(usuario.id_usuario):
            raise AccountLockedException()

        if not PasswordHasher.verify(contrasena, usuario.contrasena):
            self.repository.register_failed_attempt(usuario.id_usuario)
            raise InvalidCredentialsException()

        self.repository.reset_failed_attempts(usuario.id_usuario)

        token = JwtManager.create_token({
            "sub": str(usuario.id_usuario),
            "correo": usuario.correo,
            "id_rol": usuario.id_rol,
        })

        return {
            "access_token": token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "usuario_id": usuario.id_usuario,
            "id_rol": usuario.id_rol,
            "id_tipo_usuario": getattr(usuario, "id_tipo_usuario", None),
            "nombres": usuario.nombres,
            "apellidos": usuario.apellidos,
            "correo": usuario.correo,
            "fecha_creacion": usuario.fecha_creacion,
        }
