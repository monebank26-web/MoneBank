from pydantic import BaseModel, ConfigDict

from app.modules.control_parental.presentation.schema.limite_parental_schema import (
    LimiteParentalResponse,
)
from app.modules.control_parental.presentation.schema.solicitud_gasto_schema import (
    SolicitudGastoResponse,
)


class PermisoDependienteResponse(BaseModel):
    nombre_permiso: str
    permitido: bool

    model_config = ConfigDict(from_attributes=True)


class PanelDependienteResponse(BaseModel):
    id_control: int
    padre_nombre: str | None = None
    limite: LimiteParentalResponse | None = None
    permisos: list[PermisoDependienteResponse]
    solicitudes_pendientes: list[SolicitudGastoResponse]
