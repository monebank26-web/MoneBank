from datetime import date

from pydantic import BaseModel, Field


class CuentaCreate(BaseModel):
    saldo: float = Field(0, ge=0, le=9999999999.99)
    estado: str
    id_usuario: int


class CuentaUpdate(BaseModel):
    saldo: float = Field(None, ge=0, le=9999999999.99)
    estado: str = None
    id_usuario: int = None


class CuentaResponse(BaseModel):
    id_cuenta: int
    saldo: float
    estado: str
    id_usuario: int
    fecha_creacion: date = None

    class Config:
        from_attributes = True