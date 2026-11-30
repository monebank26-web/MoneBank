from datetime import date
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class AhorroCreate(BaseModel):
    nombre: str
    monto_objetivo: float = Field(..., ge=0, le=9999999999.99)
    saldo_inicial: float = Field(..., ge=0, le=9999999999.99)
    ahorro_automatico: bool
    estado: str
    id_tipo_ahorro: int
    id_categoria: int
    id_cuenta: int


class AhorroResponse(BaseModel):
    id_ahorro: int
    nombre: str
    monto_objetivo: Optional[Decimal] = None
    saldo_actual: Optional[Decimal] = None
    estado: str

    model_config = ConfigDict(from_attributes=True)


class MetaCreate(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=100)
    monto_objetivo: Decimal = Field(..., gt=0, max_digits=12, decimal_places=2)
    saldo_inicial: Optional[Decimal] = Field(None, ge=0, max_digits=12, decimal_places=2)
    fecha_objetivo: date
    id_categoria: int


class MetaResponse(BaseModel):
    id_ahorro: int
    nombre: str
    nombre_categoria: Optional[str] = None
    monto_objetivo: Optional[Decimal] = None
    saldo_actual: Optional[Decimal] = None
    porcentaje_completado: Optional[Decimal] = None
    monto_faltante: Optional[Decimal] = None
    fecha_objetivo: Optional[date] = None
    fecha_creacion: Optional[date] = None
    estado: str

    model_config = ConfigDict(from_attributes=True)


class ResumenGlobalMetasResponse(BaseModel):
    total_ahorrado: Decimal
    monto_objetivo_total: Decimal
    porcentaje_consolidado: Decimal
    cantidad_metas: int
    cantidad_metas_en_curso: int


class AhorroProgresoResponse(BaseModel):
    id_meta: int
    nombre: str
    monto_objetivo: Optional[Decimal] = None
    monto_acumulado: Optional[Decimal] = None
    porcentaje_avance: Optional[Decimal] = None
    monto_faltante: Optional[Decimal] = None

    model_config = ConfigDict(from_attributes=True)


class LimiteCreate(BaseModel):
    nombre: Optional[str] = Field(None, max_length=100)
    monto_limite: Decimal = Field(..., gt=0, max_digits=12, decimal_places=2)
    periodo: str
    id_categoria: int


class LimiteResponse(BaseModel):
    id_ahorro: int
    nombre: str
    nombre_categoria: Optional[str] = None
    monto_limite: Optional[Decimal] = None
    periodo: Optional[str] = None
    gasto_actual: Optional[Decimal] = None
    porcentaje_usado: Optional[Decimal] = None
    monto_disponible: Optional[Decimal] = None
    estado: str


class AlertaResponse(BaseModel):
    tipo_alerta: str
    mensaje: str
    fecha: date
