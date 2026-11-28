from datetime import datetime
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database.base import Base
from app.modules.control_parental.domain.entity.solicitud_gasto import (
    ESTADO_APROBADA,
    ESTADO_PENDIENTE,
    SolicitudGasto,
)
from app.modules.control_parental.infrastructure.model.control_parental_model import (
    ControlParentalModel,
)
from app.modules.control_parental.infrastructure.model.solicitud_gasto_model import (
    SolicitudGastoModel,
)
from app.modules.control_parental.infrastructure.repository.sql_solicitud_gasto_repository import (
    SqlSolicitudGastoRepository,
)
from app.modules.cuenta.infrastructure.model.cuenta_model import CuentaModel
from app.modules.transaccion.infrastructure.model.transaccion_model import (
    TransaccionModel,
)
from app.modules.usuario.infrastructure.model.usuario_model import UsuarioModel


@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(
        engine,
        tables=[
            UsuarioModel.__table__,
            CuentaModel.__table__,
            ControlParentalModel.__table__,
            TransaccionModel.__table__,
            SolicitudGastoModel.__table__,
        ],
    )
    Session = sessionmaker(bind=engine)
    sesion = Session()

    sesion.add_all(
        [
            UsuarioModel(
                id_usuario=20,
                nombres="Hijo",
                apellidos="Vinculado",
                correo="hijo@test.com",
                contrasena="clave",
                estado="ACTIVO",
                id_tipo_usuario=2,
            ),
            UsuarioModel(
                id_usuario=30,
                nombres="Padre",
                apellidos="Vinculado",
                correo="padre@test.com",
                contrasena="clave",
                estado="ACTIVO",
                id_tipo_usuario=1,
            ),
        ]
    )
    sesion.add(
        CuentaModel(
            id_cuenta=40,
            saldo=Decimal("1000000"),
            estado="ACTIVA",
            id_usuario=20,
        )
    )
    sesion.add(
        ControlParentalModel(
            id_control=10,
            permiso_monitoreo=True,
            fecha_inicio=datetime(2026, 1, 1).date(),
            estado="ACTIVO",
            id_usuario_parental=30,
            id_usuario_dependiente=20,
        )
    )
    sesion.commit()

    try:
        yield sesion
    finally:
        sesion.close()


def construir_solicitud(**cambios):
    datos = {
        "id_solicitud": None,
        "id_control": 10,
        "id_usuario_dependiente": 20,
        "id_usuario_parental": 30,
        "id_cuenta": 40,
        "monto": Decimal("50000"),
        "id_categoria": 3,
        "descripcion": "Mercado",
        "estado": ESTADO_PENDIENTE,
    }
    datos.update(cambios)
    return SolicitudGasto(**datos)


def test_crear_y_obtener_solicitud(session):
    repository = SqlSolicitudGastoRepository(session)

    creada = repository.crear(construir_solicitud())
    encontrada = repository.obtener_por_id(creada.id_solicitud)

    assert creada.id_solicitud is not None
    assert encontrada.id_control == 10
    assert encontrada.monto == Decimal("50000")
    assert encontrada.estado == ESTADO_PENDIENTE
    assert encontrada.fecha_creacion is not None


def test_crear_rechaza_monto_invalido(session):
    repository = SqlSolicitudGastoRepository(session)

    with pytest.raises(ValueError):
        repository.crear(construir_solicitud(monto=Decimal("0")))


def test_actualizar_guarda_decision(session):
    repository = SqlSolicitudGastoRepository(session)
    creada = repository.crear(construir_solicitud())

    creada.aprobar(id_transaccion=77)
    actualizada = repository.actualizar(creada)
    session.expire_all()

    modelo = session.get(SolicitudGastoModel, creada.id_solicitud)
    assert actualizada.estado == ESTADO_APROBADA
    assert modelo.id_transaccion == 77
    assert modelo.fecha_decision is not None


def test_actualizar_devuelve_none_si_no_existe(session):
    repository = SqlSolicitudGastoRepository(session)

    assert repository.actualizar(construir_solicitud(id_solicitud=999)) is None


def test_listar_pendientes_por_dependiente(session):
    repository = SqlSolicitudGastoRepository(session)
    repository.crear(construir_solicitud())
    aprobada = repository.crear(construir_solicitud(estado=ESTADO_APROBADA))

    pendientes = repository.listar_pendientes_por_dependiente(20)

    assert len(pendientes) == 1
    assert pendientes[0].id_solicitud != aprobada.id_solicitud


def test_listar_pendientes_por_padre_solo_relaciones_activas(session):
    repository = SqlSolicitudGastoRepository(session)
    solicitud = repository.crear(construir_solicitud())
    session.query(ControlParentalModel).filter(
        ControlParentalModel.id_control == 10
    ).update({"estado": "FINALIZADO"})
    session.commit()

    assert repository.listar_pendientes_por_padre(30) == []
    assert solicitud.id_solicitud is not None


def test_listar_por_dependiente_filtra_por_estado(session):
    repository = SqlSolicitudGastoRepository(session)
    repository.crear(construir_solicitud())
    repository.crear(construir_solicitud(estado=ESTADO_APROBADA))

    aprobadas = repository.listar_por_dependiente(20, ESTADO_APROBADA)

    assert len(aprobadas) == 1
    assert aprobadas[0].estado == ESTADO_APROBADA


def test_listar_por_padre_incluye_historial_y_filtra_estado(session):
    repository = SqlSolicitudGastoRepository(session)
    repository.crear(construir_solicitud())
    aprobada = repository.crear(construir_solicitud(estado=ESTADO_APROBADA))

    historial = repository.listar_por_padre(30)
    aprobadas = repository.listar_por_padre(30, ESTADO_APROBADA)

    assert len(historial) == 2
    assert len(aprobadas) == 1
    assert aprobadas[0].id_solicitud == aprobada.id_solicitud
    assert repository.listar_por_padre(99) == []
