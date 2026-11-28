from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.modules.control_parental.domain.entity.limite_parental import (
    ACCION_BLOQUEAR,
    ESTADO_ACTIVO,
)


class LimiteParentalRequest(BaseModel):
    limite_semanal: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    limite_mensual: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    accion_exceso: Literal["BLOQUEAR", "REQUIERE_APROBACION"] = ACCION_BLOQUEAR
    estado: Literal["ACTIVO", "INACTIVO"] = ESTADO_ACTIVO

    @model_validator(mode="after")
    def validar_rangos(self):
        if self.limite_semanal > self.limite_mensual:
            raise ValueError(
                "El límite semanal no puede ser mayor que el mensual"
            )
        return self


class LimiteParentalResponse(BaseModel):
    id_limite: int
    id_control: int
    id_usuario_dependiente: int
    id_usuario_parental: int
    limite_semanal: Decimal
    limite_mensual: Decimal
    accion_exceso: str
    estado: str

    model_config = ConfigDict(from_attributes=True)
