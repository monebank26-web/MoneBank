from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class SolicitudGastoCreate(BaseModel):
    monto: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    id_cuenta: int
    id_categoria: int
    descripcion: str | None = Field(default=None, max_length=255)


class SolicitudGastoResponse(BaseModel):
    id_solicitud: int
    id_control: int
    id_usuario_dependiente: int
    id_usuario_parental: int
    id_cuenta: int
    monto: Decimal
    id_categoria: int | None = None
    descripcion: str | None = None
    estado: str
    fecha_creacion: datetime
    fecha_decision: datetime | None = None
    id_transaccion: int | None = None

    model_config = ConfigDict(from_attributes=True)
