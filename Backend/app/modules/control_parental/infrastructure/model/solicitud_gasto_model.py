from datetime import datetime, timezone

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
)

from app.core.database.base import Base


class SolicitudGastoModel(Base):
    __tablename__ = "control_parental_solicitud_gasto"

    id_solicitud = Column(Integer, primary_key=True, index=True)
    id_control = Column(
        Integer,
        ForeignKey("control_parental.id_control", ondelete="CASCADE"),
        nullable=False,
    )
    id_usuario_dependiente = Column(
        Integer,
        ForeignKey("usuario.id_usuario"),
        nullable=False,
    )
    id_usuario_parental = Column(
        Integer,
        ForeignKey("usuario.id_usuario"),
        nullable=False,
    )
    id_cuenta = Column(
        Integer,
        ForeignKey("cuenta.id_cuenta"),
        nullable=False,
    )
    monto = Column(Numeric(12, 2), nullable=False)
    id_categoria = Column(Integer, nullable=True)
    descripcion = Column(String(255), nullable=True)
    estado = Column(String(20), nullable=False, default="PENDIENTE")
    fecha_creacion = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )
    fecha_decision = Column(DateTime, nullable=True)
    motivo_rechazo = Column(String(255), nullable=True)
    id_transaccion = Column(
        Integer,
        ForeignKey("transaccion.id_transaccion"),
        nullable=True,
    )

    __table_args__ = (
        CheckConstraint(
            "monto > 0",
            name="ck_solicitud_gasto_monto_positivo",
        ),
        CheckConstraint(
            "estado IN ('PENDIENTE', 'APROBADA', 'RECHAZADA', 'CANCELADA')",
            name="ck_solicitud_gasto_estado",
        ),
    )
