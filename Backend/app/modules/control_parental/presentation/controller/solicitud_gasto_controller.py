from fastapi import Depends

from app.core.database.unit_of_work import UnitOfWork
from app.core.dependencies.repositories import get_unit_of_work
from app.modules.control_parental.application.use_cases.aprobar_solicitud_gasto import (
    AprobarSolicitudGasto,
)
from app.modules.control_parental.application.use_cases.crear_solicitud_gasto import (
    CrearSolicitudGasto,
)
from app.modules.control_parental.application.use_cases.historial_solicitudes_gasto import (
    ObtenerHistorialSolicitudesGasto,
)
from app.modules.control_parental.application.use_cases.listar_solicitudes_gasto import (
    ListarSolicitudesGastoPendientes,
    ObtenerSolicitudGasto,
)
from app.modules.control_parental.application.use_cases.rechazar_solicitud_gasto import (
    RechazarSolicitudGasto,
)
from app.modules.control_parental.presentation.schema.solicitud_gasto_schema import (
    SolicitudGastoCreate,
)


class SolicitudGastoController:

    def __init__(self, unit_of_work: UnitOfWork):
        self.unit_of_work = unit_of_work

    def crear_solicitud(self, data: SolicitudGastoCreate, current_user):
        try:
            solicitud = CrearSolicitudGasto(self.unit_of_work).execute(
                current_user.id_usuario,
                data.model_dump(),
            )
            self.unit_of_work.commit()
            return solicitud
        except Exception:
            self.unit_of_work.rollback()
            raise

    def listar_pendientes(self, current_user, id_dependiente=None):
        return ListarSolicitudesGastoPendientes(self.unit_of_work).execute(
            current_user.id_usuario,
            id_dependiente,
        )

    def obtener_solicitud(self, id_solicitud: int, current_user):
        return ObtenerSolicitudGasto(self.unit_of_work).execute(
            id_solicitud,
            current_user,
        )

    def aprobar_solicitud(self, id_solicitud: int, current_user):
        try:
            solicitud = AprobarSolicitudGasto(self.unit_of_work).execute(
                id_solicitud,
                current_user.id_usuario,
            )
            self.unit_of_work.commit()
            return solicitud
        except Exception:
            self.unit_of_work.rollback()
            raise

    def rechazar_solicitud(
        self,
        id_solicitud: int,
        current_user,
    ):
        try:
            solicitud = RechazarSolicitudGasto(self.unit_of_work).execute(
                id_solicitud,
                current_user.id_usuario,
            )
            self.unit_of_work.commit()
            return solicitud
        except Exception:
            self.unit_of_work.rollback()
            raise

    def obtener_historial(
        self,
        current_user,
        id_dependiente=None,
        estado=None,
    ):
        return ObtenerHistorialSolicitudesGasto(self.unit_of_work).execute(
            current_user,
            id_dependiente,
            estado,
        )


def get_solicitud_gasto_controller(
    unit_of_work: UnitOfWork = Depends(get_unit_of_work),
) -> SolicitudGastoController:
    return SolicitudGastoController(unit_of_work)
