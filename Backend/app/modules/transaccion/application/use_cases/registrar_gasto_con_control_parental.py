from decimal import Decimal

from app.modules.control_parental.application.use_cases.crear_solicitud_gasto import (
    CrearSolicitudGasto,
)
from app.modules.control_parental.domain.entity.limite_parental import (
    ACCION_BLOQUEAR,
    ACCION_REQUIERE_APROBACION,
    LimiteParental,
)
from app.modules.transaccion.application.use_cases.registrar_gasto import (
    RegistrarGasto,
)
from app.shared.exceptions.control_parental_errors import (
    GastoBloqueadoPorControlParental,
)


PERMISO_BLOQUEAR_GASTOS = "BLOQUEAR_GASTOS"


class RegistrarGastoConControlParental:

    def __init__(self, unit_of_work):
        self.unit_of_work = unit_of_work

    def execute(self, transaccion_data, id_usuario):
        vinculo = (
            self.unit_of_work.parentales.obtener_vinculo_activo_por_dependiente(
                id_usuario
            )
        )

        if not vinculo:
            return RegistrarGasto(self.unit_of_work.transacciones).execute(
                transaccion_data,
                id_usuario,
            )

        self._validar_permisos(vinculo)

        if self._requiere_aprobacion(vinculo, transaccion_data):
            return self._crear_solicitud(vinculo, transaccion_data)

        return RegistrarGasto(self.unit_of_work.transacciones).execute(
            transaccion_data,
            id_usuario,
        )

    def _validar_permisos(self, vinculo):
        permisos = {
            permiso.nombre_permiso: permiso.permitido
            for permiso in self.unit_of_work.parentales.listar_permisos(
                vinculo.id_control
            )
        }
        if permisos.get(PERMISO_BLOQUEAR_GASTOS, False):
            raise GastoBloqueadoPorControlParental()

    def _requiere_aprobacion(self, vinculo, transaccion_data):
        limite = (
            self.unit_of_work.limites_parentales.obtener_activo_por_dependiente(
                vinculo.id_usuario_dependiente
            )
        )
        if not limite or not limite.esta_activo():
            return False

        monto = Decimal(str(transaccion_data.get("monto") or 0))
        inicio_semana, fin_semana = LimiteParental.rango_semanal()
        inicio_mes, fin_mes = LimiteParental.rango_mensual()

        consumo_semanal = self.unit_of_work.limites_parentales.obtener_consumo(
            transaccion_data["id_cuenta"],
            inicio_semana,
            fin_semana,
        )
        consumo_mensual = self.unit_of_work.limites_parentales.obtener_consumo(
            transaccion_data["id_cuenta"],
            inicio_mes,
            fin_mes,
        )

        if not limite.excede(
            consumo_semanal + monto,
            consumo_mensual + monto,
        ):
            return False

        if limite.accion_exceso == ACCION_BLOQUEAR:
            raise GastoBloqueadoPorControlParental()

        return limite.accion_exceso == ACCION_REQUIERE_APROBACION

    def _crear_solicitud(self, vinculo, transaccion_data):
        return CrearSolicitudGasto(self.unit_of_work).execute(
            vinculo.id_usuario_dependiente,
            {
                "monto": transaccion_data["monto"],
                "id_cuenta": transaccion_data["id_cuenta"],
                "id_categoria": transaccion_data["id_categoria"],
                "descripcion": transaccion_data.get("descripcion"),
            },
        )
