from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal


ESTADO_PENDIENTE = "PENDIENTE"
ESTADO_APROBADA = "APROBADA"
ESTADO_RECHAZADA = "RECHAZADA"
ESTADO_CANCELADA = "CANCELADA"
ESTADOS_VALIDOS = {
    ESTADO_PENDIENTE,
    ESTADO_APROBADA,
    ESTADO_RECHAZADA,
    ESTADO_CANCELADA,
}


@dataclass
class SolicitudGasto:
    id_solicitud: int | None
    id_control: int
    id_usuario_dependiente: int
    id_usuario_parental: int
    id_cuenta: int
    monto: Decimal
    id_categoria: int | None = None
    descripcion: str | None = None
    estado: str = ESTADO_PENDIENTE
    fecha_creacion: datetime | None = None
    fecha_decision: datetime | None = None
    motivo_rechazo: str | None = None
    id_transaccion: int | None = None

    def validar(self):
        self.monto = self._a_decimal(self.monto)
        self.estado = str(self.estado).upper()

        if self.monto <= Decimal("0"):
            raise ValueError("El monto de la solicitud debe ser mayor que cero")
        if self.estado not in ESTADOS_VALIDOS:
            raise ValueError("El estado de la solicitud no es válido")
        return self

    def esta_pendiente(self):
        return self.estado == ESTADO_PENDIENTE

    def pertenece_al_dependiente(self, id_usuario):
        return self.id_usuario_dependiente == id_usuario

    def pertenece_al_padre(self, id_usuario):
        return self.id_usuario_parental == id_usuario

    def aprobar(self, id_transaccion):
        if not self.esta_pendiente():
            raise ValueError("Solo una solicitud pendiente puede aprobarse")
        if not id_transaccion:
            raise ValueError("La transacción aprobada es obligatoria")
        self.estado = ESTADO_APROBADA
        self.id_transaccion = id_transaccion
        self.fecha_decision = self._ahora()
        self.motivo_rechazo = None
        return self

    def rechazar(self):
        if not self.esta_pendiente():
            raise ValueError("Solo una solicitud pendiente puede rechazarse")
        self.estado = ESTADO_RECHAZADA
        self.motivo_rechazo = None
        self.fecha_decision = self._ahora()
        return self

    def cancelar(self):
        if not self.esta_pendiente():
            raise ValueError("Solo una solicitud pendiente puede cancelarse")
        self.estado = ESTADO_CANCELADA
        self.fecha_decision = self._ahora()
        return self

    @staticmethod
    def _ahora():
        return datetime.now(timezone.utc).replace(tzinfo=None)

    @staticmethod
    def _a_decimal(valor):
        return Decimal(str(valor or 0))
