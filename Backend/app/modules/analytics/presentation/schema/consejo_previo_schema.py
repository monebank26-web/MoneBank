from decimal import Decimal
from pydantic import BaseModel, Field


class ConsejoPrevioRequest(BaseModel):
    monto: Decimal = Field(
        ...,
        gt=0,
        max_digits=12,
        decimal_places=2,
        description="Monto del gasto proyectado, entre 0.01 y 9999999999.99"
    )
    id_categoria: int = Field(..., gt=0, description="ID de la categoría del gasto")


class ConsejoPrevioResponse(BaseModel):
    consejo: str
    generado_con_ia: bool
