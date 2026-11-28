from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.modules.control_parental.domain.entity.limite_parental import (
    ESTADO_ACTIVO,
    ESTADO_INACTIVO,
    LimiteParental,
)
from app.modules.control_parental.domain.interface.limite_parental_repository import (
    LimiteParentalRepository,
)
from app.modules.control_parental.infrastructure.model.limite_parental_model import (
    LimiteParentalModel,
)
from app.modules.transaccion.domain.entity.trans_entity import Transaccion
from app.modules.transaccion.infrastructure.model.tipo_transaccion_model import (
    TipoTransaccionModel,
)
from app.modules.transaccion.infrastructure.model.transaccion_model import (
    TransaccionModel,
)


class SqlLimiteParentalRepository(LimiteParentalRepository):

    def __init__(self, db: Session):
        self.db = db

    def obtener_por_control(self, id_control):
        model = (
            self.db.query(LimiteParentalModel)
            .filter(LimiteParentalModel.id_control == id_control)
            .first()
        )
        return self._to_entity(model) if model else None

    def obtener_activo_por_dependiente(self, id_usuario_dependiente):
        model = (
            self.db.query(LimiteParentalModel)
            .filter(
                LimiteParentalModel.id_usuario_dependiente
                == id_usuario_dependiente,
                LimiteParentalModel.estado == ESTADO_ACTIVO,
            )
            .first()
        )
        return self._to_entity(model) if model else None

    def guardar(self, limite):
        limite.validar()
        model = LimiteParentalModel(
            id_control=limite.id_control,
            id_usuario_dependiente=limite.id_usuario_dependiente,
            id_usuario_parental=limite.id_usuario_parental,
            limite_semanal=limite.limite_semanal,
            limite_mensual=limite.limite_mensual,
            accion_exceso=limite.accion_exceso,
            estado=limite.estado,
        )
        self.db.add(model)
        self.db.flush()
        self.db.refresh(model)
        return self._to_entity(model)

    def actualizar(self, limite):
        limite.validar()
        model = (
            self.db.query(LimiteParentalModel)
            .filter(LimiteParentalModel.id_limite == limite.id_limite)
            .first()
        )
        if not model:
            return None

        model.id_control = limite.id_control
        model.id_usuario_dependiente = limite.id_usuario_dependiente
        model.id_usuario_parental = limite.id_usuario_parental
        model.limite_semanal = limite.limite_semanal
        model.limite_mensual = limite.limite_mensual
        model.accion_exceso = limite.accion_exceso
        model.estado = limite.estado

        self.db.flush()
        self.db.refresh(model)
        return self._to_entity(model)

    def desactivar_por_control(self, id_control):
        filas = (
            self.db.query(LimiteParentalModel)
            .filter(LimiteParentalModel.id_control == id_control)
            .update(
                {
                    "estado": ESTADO_INACTIVO,
                    "fecha_actualizacion": datetime.now(timezone.utc).replace(
                        tzinfo=None
                    ),
                },
                synchronize_session=False,
            )
        )
        self.db.flush()
        return filas > 0

    def obtener_consumo(self, id_cuenta, fecha_desde, fecha_hasta, id_categoria=None):
        desde = self._inicio_del_dia(fecha_desde)
        hasta = self._inicio_del_dia(fecha_hasta + timedelta(days=1))

        consulta = (
            self.db.query(func.coalesce(func.sum(TransaccionModel.monto), 0))
            .join(
                TipoTransaccionModel,
                TransaccionModel.id_tipo_transaccion
                == TipoTransaccionModel.id_tipo_transaccion,
            )
            .filter(
                TransaccionModel.id_cuenta == id_cuenta,
                TipoTransaccionModel.nombre_tipo_transaccion
                == Transaccion.TIPO_GASTO,
                TransaccionModel.estado == "COMPLETADA",
                TransaccionModel.fecha >= desde,
                TransaccionModel.fecha < hasta,
            )
        )

        if id_categoria is not None:
            consulta = consulta.filter(
                TransaccionModel.id_categoria == id_categoria
            )

        total = consulta.scalar()
        return Decimal(str(total or 0))

    @staticmethod
    def _inicio_del_dia(fecha):
        if isinstance(fecha, datetime):
            fecha = fecha.date()
        if not isinstance(fecha, date):
            raise ValueError("Las fechas del periodo deben ser válidas")
        return datetime.combine(fecha, time.min)

    @staticmethod
    def _to_entity(model):
        return LimiteParental(
            id_limite=model.id_limite,
            id_control=model.id_control,
            id_usuario_dependiente=model.id_usuario_dependiente,
            id_usuario_parental=model.id_usuario_parental,
            limite_semanal=Decimal(str(model.limite_semanal)),
            limite_mensual=Decimal(str(model.limite_mensual)),
            accion_exceso=model.accion_exceso,
            estado=model.estado,
        )
