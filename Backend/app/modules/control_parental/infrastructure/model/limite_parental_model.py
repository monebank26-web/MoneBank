from datetime import datetime, timezone

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
)

from app.core.database.base import Base


class LimiteParentalModel(Base):
    __tablename__ = "limite_parental"

    id_limite = Column(Integer, primary_key=True, index=True)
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
    limite_semanal = Column(Numeric(12, 2), nullable=False)
    limite_mensual = Column(Numeric(12, 2), nullable=False)
    accion_exceso = Column(String(30), nullable=False, default="BLOQUEAR")
    estado = Column(String(20), nullable=False, default="ACTIVO")
    fecha_creacion = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )
    fecha_actualizacion = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )

    __table_args__ = (
        UniqueConstraint("id_control", name="uq_limite_parental_control"),
        CheckConstraint(
            "limite_semanal > 0",
            name="ck_limite_parental_semanal_positivo",
        ),
        CheckConstraint(
            "limite_mensual > 0",
            name="ck_limite_parental_mensual_positivo",
        ),
        CheckConstraint(
            "limite_semanal <= limite_mensual",
            name="ck_limite_parental_semanal_mensual",
        ),
        CheckConstraint(
            "accion_exceso IN ('BLOQUEAR', 'REQUIERE_APROBACION')",
            name="ck_limite_parental_accion_exceso",
        ),
        CheckConstraint(
            "estado IN ('ACTIVO', 'INACTIVO')",
            name="ck_limite_parental_estado",
        ),
    )
