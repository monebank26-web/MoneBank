from datetime import datetime, timezone

from app.modules.control_parental.application.use_cases._validaciones_decision_solicitud_gasto import (
    validar_solicitud_decidible,
)
from app.modules.transaccion.application.use_cases.registrar_gasto import (
    RegistrarGasto,
)
from app.shared.exceptions.control_parental_errors import (
    SolicitudGastoInvalida,
)


class AprobarSolicitudGasto:

    def __init__(self, unit_of_work):
        self.unit_of_work = unit_of_work

    def execute(self, id_solicitud, id_padre):
        solicitud = validar_solicitud_decidible(
            self.unit_of_work,
            id_solicitud,
            id_padre,
        )

        datos_gasto = {
            "monto": solicitud.monto,
            "fecha": datetime.now(timezone.utc).replace(tzinfo=None),
            "descripcion": solicitud.descripcion,
            "id_tipo_transaccion": None,
            "id_cuenta": solicitud.id_cuenta,
            "id_categoria": solicitud.id_categoria,
            "id_ahorro": None,
        }
        gasto = RegistrarGasto(self.unit_of_work.transacciones).execute(
            datos_gasto,
            solicitud.id_usuario_dependiente,
        )
        id_transaccion = self._obtener_id_transaccion(gasto)

        solicitud.aprobar(id_transaccion)
        return self.unit_of_work.solicitudes_gasto.actualizar(solicitud)

    @staticmethod
    def _obtener_id_transaccion(gasto):
        if isinstance(gasto, dict):
            id_transaccion = gasto.get("id_transaccion")
        else:
            id_transaccion = getattr(gasto, "id_transaccion", None)
        if not id_transaccion:
            raise SolicitudGastoInvalida(
                "No se pudo registrar la transacción aprobada"
            )
        return id_transaccion
