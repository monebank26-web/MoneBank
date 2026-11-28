from datetime import datetime, timezone
from decimal import Decimal

from app.modules.control_parental.application.use_cases._validaciones_solicitud_gasto import (
    validar_padre_vinculado,
)
from app.modules.control_parental.domain.entity.limite_parental import (
    UMBRAL_ALERTA,
    LimiteParental,
)
from app.shared.exceptions.control_parental_errors import (
    SolicitudGastoNoAutorizada,
)


PERMISO_ALERTAS = "CONSULTAR_TRANSACCIONES"


class ObtenerAlertasParentales:

    def __init__(self, unit_of_work):
        self.unit_of_work = unit_of_work

    def execute(self, id_padre, id_hijo=None):
        ahora = datetime.now(timezone.utc).replace(tzinfo=None)

        if id_hijo is not None:
            vinculo = validar_padre_vinculado(
                self.unit_of_work,
                id_padre,
                id_hijo,
            )
            self._validar_permiso(vinculo)
            hijo = self.unit_of_work.usuarios.get_by_id(id_hijo)
            return self._alertas_de_hijo(
                id_padre,
                vinculo,
                hijo,
                ahora,
            )

        alertas = []
        for hijo in self.unit_of_work.parentales.listar_hijos(id_padre):
            vinculo = self.unit_of_work.parentales.obtener_vinculo(
                id_padre,
                self._id_de(hijo),
            )
            if not vinculo or not self._tiene_permiso(vinculo):
                continue
            alertas.extend(
                self._alertas_de_hijo(id_padre, vinculo, hijo, ahora)
            )

        return sorted(alertas, key=lambda alerta: alerta["fecha"], reverse=True)

    def _alertas_de_hijo(self, id_padre, vinculo, hijo, ahora):
        id_hijo = self._id_de(hijo)
        nombre_hijo = self._nombre_de(hijo)
        alertas = []

        pendientes = [
            solicitud
            for solicitud in self.unit_of_work.solicitudes_gasto.listar_pendientes_por_dependiente(
                id_hijo
            )
            if solicitud.id_control == vinculo.id_control
            and solicitud.id_usuario_parental == id_padre
        ]
        if pendientes:
            cantidad = len(pendientes)
            ultima = pendientes[0]
            alertas.append({
                "id_hijo": id_hijo,
                "nombre_hijo": nombre_hijo,
                "tipo_alerta": "SOLICITUD_PENDIENTE",
                "mensaje": (
                    f"Tienes {cantidad} solicitud de gasto pendiente de aprobación."
                    if cantidad == 1
                    else f"Tienes {cantidad} solicitudes de gasto pendientes de aprobación."
                ),
                "fecha": ultima.fecha_creacion or ahora,
                "id_solicitud": ultima.id_solicitud,
            })

        cuenta = self.unit_of_work.cuentas.get_cuenta_por_usuario(id_hijo)
        limite = self.unit_of_work.limites_parentales.obtener_activo_por_dependiente(
            id_hijo
        )

        if cuenta and limite and limite.esta_activo():
            periodos = (
                ("SEMANAL", LimiteParental.rango_semanal()),
                ("MENSUAL", LimiteParental.rango_mensual()),
            )
            for periodo, (desde, hasta) in periodos:
                limite_periodo = (
                    limite.limite_semanal
                    if periodo == "SEMANAL"
                    else limite.limite_mensual
                )
                consumo = self.unit_of_work.limites_parentales.obtener_consumo(
                    cuenta.id_cuenta,
                    desde,
                    hasta,
                )
                porcentaje = (
                    Decimal(str(consumo)) / Decimal(str(limite_periodo)) * 100
                )
                if porcentaje < UMBRAL_ALERTA:
                    continue

                superado = porcentaje > 100
                alertas.append({
                    "id_hijo": id_hijo,
                    "nombre_hijo": nombre_hijo,
                    "tipo_alerta": (
                        "LIMITE_SUPERADO" if superado else "LIMITE_PREVENTIVO"
                    ),
                    "mensaje": (
                        f"{nombre_hijo} superó el límite {periodo.lower()}: "
                        f"lleva {porcentaje:.0f}% del presupuesto asignado."
                        if superado
                        else f"{nombre_hijo} está cerca del límite {periodo.lower()}: "
                        f"lleva {porcentaje:.0f}% del presupuesto asignado."
                    ),
                    "fecha": ahora,
                    "periodo": periodo,
                    "consumo": Decimal(str(consumo)),
                    "limite": Decimal(str(limite_periodo)),
                    "porcentaje_usado": porcentaje.quantize(Decimal("0.1")),
                })

        return sorted(alertas, key=lambda alerta: alerta["fecha"], reverse=True)

    def _validar_permiso(self, vinculo):
        if not self._tiene_permiso(vinculo):
            raise SolicitudGastoNoAutorizada(
                "El permiso de consultar transacciones está desactivado"
            )

    def _tiene_permiso(self, vinculo):
        permisos = {
            permiso.nombre_permiso: permiso.permitido
            for permiso in self.unit_of_work.parentales.listar_permisos(
                vinculo.id_control
            )
        }
        return bool(permisos.get(PERMISO_ALERTAS, False))

    @staticmethod
    def _id_de(hijo):
        if isinstance(hijo, dict):
            return hijo.get("id_usuario")
        return getattr(hijo, "id_usuario", None)

    @staticmethod
    def _nombre_de(hijo):
        if isinstance(hijo, dict):
            nombres = hijo.get("nombres") or ""
            apellidos = hijo.get("apellidos") or ""
        else:
            nombres = getattr(hijo, "nombres", "") or ""
            apellidos = getattr(hijo, "apellidos", "") or ""
        return f"{nombres} {apellidos}".strip()
