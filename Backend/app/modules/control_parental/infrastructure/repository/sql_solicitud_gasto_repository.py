from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.modules.control_parental.domain.entity.solicitud_gasto import (
    ESTADO_APROBADA,
    ESTADO_CANCELADA,
    ESTADO_PENDIENTE,
    SolicitudGasto,
)
from app.modules.control_parental.domain.interface.solicitud_gasto_repository import (
    SolicitudGastoRepository,
)
from app.modules.control_parental.infrastructure.model.control_parental_model import (
    ControlParentalModel,
)
from app.modules.control_parental.infrastructure.model.solicitud_gasto_model import (
    SolicitudGastoModel,
)


class SqlSolicitudGastoRepository(SolicitudGastoRepository):

    def __init__(self, db: Session):
        self.db = db

    def crear(self, solicitud):
        solicitud.validar()
        model = SolicitudGastoModel(
            id_control=solicitud.id_control,
            id_usuario_dependiente=solicitud.id_usuario_dependiente,
            id_usuario_parental=solicitud.id_usuario_parental,
            id_cuenta=solicitud.id_cuenta,
            monto=solicitud.monto,
            id_categoria=solicitud.id_categoria,
            descripcion=solicitud.descripcion,
            estado=solicitud.estado,
            fecha_decision=solicitud.fecha_decision,
            motivo_rechazo=solicitud.motivo_rechazo,
            id_transaccion=solicitud.id_transaccion,
        )
        self.db.add(model)
        self.db.flush()
        self.db.refresh(model)
        return self._to_entity(model)

    def obtener_por_id(self, id_solicitud):
        model = (
            self.db.query(SolicitudGastoModel)
            .filter(SolicitudGastoModel.id_solicitud == id_solicitud)
            .first()
        )
        return self._to_entity(model) if model else None

    def actualizar(self, solicitud):
        solicitud.validar()
        model = (
            self.db.query(SolicitudGastoModel)
            .filter(SolicitudGastoModel.id_solicitud == solicitud.id_solicitud)
            .first()
        )
        if not model:
            return None

        model.id_control = solicitud.id_control
        model.id_usuario_dependiente = solicitud.id_usuario_dependiente
        model.id_usuario_parental = solicitud.id_usuario_parental
        model.id_cuenta = solicitud.id_cuenta
        model.monto = solicitud.monto
        model.id_categoria = solicitud.id_categoria
        model.descripcion = solicitud.descripcion
        model.estado = solicitud.estado
        model.fecha_decision = solicitud.fecha_decision
        model.motivo_rechazo = solicitud.motivo_rechazo
        model.id_transaccion = solicitud.id_transaccion

        self.db.flush()
        self.db.refresh(model)
        return self._to_entity(model)

    def listar_pendientes_por_dependiente(self, id_usuario_dependiente):
        models = (
            self.db.query(SolicitudGastoModel)
            .filter(
                SolicitudGastoModel.id_usuario_dependiente
                == id_usuario_dependiente,
                SolicitudGastoModel.estado == ESTADO_PENDIENTE,
            )
            .order_by(desc(SolicitudGastoModel.fecha_creacion))
            .all()
        )
        return [self._to_entity(model) for model in models]

    def listar_pendientes_por_padre(self, id_usuario_parental):
        models = (
            self.db.query(SolicitudGastoModel)
            .join(
                ControlParentalModel,
                SolicitudGastoModel.id_control
                == ControlParentalModel.id_control,
            )
            .filter(
                ControlParentalModel.id_usuario_parental
                == id_usuario_parental,
                ControlParentalModel.estado == "ACTIVO",
                SolicitudGastoModel.id_usuario_dependiente
                == ControlParentalModel.id_usuario_dependiente,
                SolicitudGastoModel.id_usuario_parental
                == id_usuario_parental,
                SolicitudGastoModel.estado == ESTADO_PENDIENTE,
            )
            .order_by(desc(SolicitudGastoModel.fecha_creacion))
            .all()
        )
        return [self._to_entity(model) for model in models]

    def listar_por_dependiente(self, id_usuario_dependiente, estado=None):
        consulta = self.db.query(SolicitudGastoModel).filter(
            SolicitudGastoModel.id_usuario_dependiente
            == id_usuario_dependiente
        )
        if estado:
            consulta = consulta.filter(SolicitudGastoModel.estado == estado)
        models = consulta.order_by(
            desc(SolicitudGastoModel.fecha_creacion)
        ).all()
        return [self._to_entity(model) for model in models]

    def listar_por_padre(self, id_usuario_parental, estado=None):
        consulta = self.db.query(SolicitudGastoModel).filter(
            SolicitudGastoModel.id_usuario_parental == id_usuario_parental
        )
        if estado:
            consulta = consulta.filter(SolicitudGastoModel.estado == estado)
        models = consulta.order_by(
            desc(SolicitudGastoModel.fecha_creacion)
        ).all()
        return [self._to_entity(model) for model in models]

    def existe_solicitud_aprobada(self, id_transaccion):
        return self.db.query(SolicitudGastoModel).filter(
            SolicitudGastoModel.id_transaccion == id_transaccion,
            SolicitudGastoModel.estado == ESTADO_APROBADA,
        ).first() is not None

    def cancelar_pendientes_por_control(self, id_control):
        filas = (
            self.db.query(SolicitudGastoModel)
            .filter(
                SolicitudGastoModel.id_control == id_control,
                SolicitudGastoModel.estado == ESTADO_PENDIENTE,
            )
            .update(
                {
                    "estado": ESTADO_CANCELADA,
                    "fecha_decision": datetime.now(timezone.utc).replace(
                        tzinfo=None
                    ),
                    "motivo_rechazo": None,
                },
                synchronize_session=False,
            )
        )
        self.db.flush()
        return filas > 0

    @staticmethod
    def _to_entity(model):
        return SolicitudGasto(
            id_solicitud=model.id_solicitud,
            id_control=model.id_control,
            id_usuario_dependiente=model.id_usuario_dependiente,
            id_usuario_parental=model.id_usuario_parental,
            id_cuenta=model.id_cuenta,
            monto=Decimal(str(model.monto)),
            id_categoria=model.id_categoria,
            descripcion=model.descripcion,
            estado=model.estado,
            fecha_creacion=model.fecha_creacion,
            fecha_decision=model.fecha_decision,
            motivo_rechazo=model.motivo_rechazo,
            id_transaccion=model.id_transaccion,
        )
