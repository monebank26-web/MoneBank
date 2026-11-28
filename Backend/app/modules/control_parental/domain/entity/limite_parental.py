from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

from app.shared.utils.fechas import hoy_colombia


ACCION_BLOQUEAR = "BLOQUEAR"
ACCION_REQUIERE_APROBACION = "REQUIERE_APROBACION"
ACCIONES_VALIDAS = {ACCION_BLOQUEAR, ACCION_REQUIERE_APROBACION}
UMBRAL_ALERTA = Decimal("80")

ESTADO_ACTIVO = "ACTIVO"
ESTADO_INACTIVO = "INACTIVO"
ESTADOS_VALIDOS = {ESTADO_ACTIVO, ESTADO_INACTIVO}


@dataclass
class LimiteParental:
    id_limite: int | None
    id_control: int
    id_usuario_dependiente: int
    id_usuario_parental: int
    limite_semanal: Decimal
    limite_mensual: Decimal
    accion_exceso: str = ACCION_BLOQUEAR
    estado: str = ESTADO_ACTIVO

    def validar(self):
        self.limite_semanal = self._a_decimal(self.limite_semanal)
        self.limite_mensual = self._a_decimal(self.limite_mensual)
        self.accion_exceso = str(self.accion_exceso).upper()
        self.estado = str(self.estado).upper()

        if self.limite_semanal <= Decimal("0"):
            raise ValueError("El límite semanal debe ser mayor que cero")
        if self.limite_mensual <= Decimal("0"):
            raise ValueError("El límite mensual debe ser mayor que cero")
        if self.limite_semanal > self.limite_mensual:
            raise ValueError("El límite semanal no puede ser mayor que el mensual")
        if self.accion_exceso not in ACCIONES_VALIDAS:
            raise ValueError("La acción al superar el límite no es válida")
        if self.estado not in ESTADOS_VALIDOS:
            raise ValueError("El estado del límite parental no es válido")
        return self

    def esta_activo(self):
        return self.estado == ESTADO_ACTIVO

    def excede(self, consumo_semanal, consumo_mensual):
        return (
            self._a_decimal(consumo_semanal) > self.limite_semanal
            or self._a_decimal(consumo_mensual) > self.limite_mensual
        )

    @staticmethod
    def rango_semanal(fecha_actual: date = None):
        fecha = fecha_actual or hoy_colombia()
        inicio = fecha - timedelta(days=fecha.weekday())
        return inicio, fecha

    @staticmethod
    def rango_mensual(fecha_actual: date = None):
        fecha = fecha_actual or hoy_colombia()
        return fecha.replace(day=1), fecha

    @staticmethod
    def _a_decimal(valor):
        return Decimal(str(valor or 0))
