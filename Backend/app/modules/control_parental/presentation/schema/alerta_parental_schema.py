from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class AlertaParentalResponse(BaseModel):
    id_hijo: int
    nombre_hijo: str
    tipo_alerta: str
    mensaje: str
    fecha: datetime
    periodo: str | None = None
    consumo: Decimal | None = None
    limite: Decimal | None = None
    porcentaje_usado: Decimal | None = None
    id_solicitud: int | None = None

    model_config = ConfigDict(from_attributes=True)
