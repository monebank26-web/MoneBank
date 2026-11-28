from datetime import date

from pydantic import BaseModel


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int

    usuario_id: int
    id_rol: int
    id_tipo_usuario: int | None = None

    nombres: str
    apellidos: str
    correo: str

    fecha_creacion: date