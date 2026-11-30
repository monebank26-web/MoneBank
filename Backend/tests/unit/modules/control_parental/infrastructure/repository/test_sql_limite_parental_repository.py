from datetime import date, datetime
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database.base import Base
from app.modules.control_parental.domain.entity.limite_parental import (
    ACCION_REQUIERE_APROBACION,
    ESTADO_ACTIVO,
    ESTADO_INACTIVO,
    LimiteParental,
)
from app.modules.control_parental.infrastructure.model.control_parental_model import (
    ControlParentalModel,
)
from app.modules.control_parental.infrastructure.model.limite_parental_model import (
    LimiteParentalModel,
)
from app.modules.control_parental.infrastructure.repository.sql_limite_parental_repository import (
    SqlLimiteParentalRepository,
)
from app.modules.transaccion.infrastructure.model.tipo_transaccion_model import (
    TipoTransaccionModel,
)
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
            ControlParentalModel.__table__,
            LimiteParentalModel.__table__,
            TipoTransaccionModel.__table__,
            TransaccionModel.__table__,
        ],
    )
    Session = sessionmaker(bind=engine)
    sesion = Session()

    sesion.add_all(
        [
            UsuarioModel(
                id_usuario=10,
                nombres="Padre",
                apellidos="Vinculado",
                correo="padre@test.com",
                contrasena="clave",
                estado="ACTIVO",
            ),
            UsuarioModel(
                id_usuario=20,
                nombres="Hijo",
                apellidos="Vinculado",
                correo="hijo@test.com",
                contrasena="clave",
                estado="ACTIVO",
            ),
        ]
    )
    sesion.add(
        ControlParentalModel(
            id_control=1,
            permiso_monitoreo=True,
            fecha_inicio=date(2026, 1, 1),
            estado="ACTIVO",
            id_usuario_parental=10,
            id_usuario_dependiente=20,
        )
    )
    sesion.commit()

    try:
        yield sesion
    finally:
        sesion.close()


def construir_limite(**cambios):
    datos = {
        "id_limite": None,
        "id_control": 1,
        "id_usuario_dependiente": 20,
        "id_usuario_parental": 10,
        "limite_semanal": Decimal("100000"),
        "limite_mensual": Decimal("400000"),
        "accion_exceso": ACCION_REQUIERE_APROBACION,
        "estado": ESTADO_ACTIVO,
    }
    datos.update(cambios)
    return LimiteParental(**datos)


def crear_transaccion(session, **cambios):
    datos = {
        "monto": Decimal("100.00"),
        "fecha": datetime(2026, 11, 23, 10, 0),
        "estado": "COMPLETADA",
        "id_tipo_transaccion": 1,
        "id_cuenta": 7,
        "id_categoria": 3,
        "id_ahorro": None,
    }
    datos.update(cambios)
    transaccion = TransaccionModel(**datos)
    session.add(transaccion)
    return transaccion


def crear_catalogo_tipos(session):
    session.add_all(
        [
            TipoTransaccionModel(
                id_tipo_transaccion=1,
                nombre_tipo_transaccion="GASTO",
            ),
            TipoTransaccionModel(
                id_tipo_transaccion=2,
                nombre_tipo_transaccion="INGRESO",
            ),
        ]
    )
    session.commit()


def test_guardar_y_obtener_por_control(session):
    repository = SqlLimiteParentalRepository(session)

    guardado = repository.guardar(construir_limite())
    encontrado = repository.obtener_por_control(1)

    assert guardado.id_limite is not None
    assert encontrado.limite_semanal == Decimal("100000")
    assert encontrado.limite_mensual == Decimal("400000")
    assert encontrado.accion_exceso == ACCION_REQUIERE_APROBACION
    assert encontrado.estado == ESTADO_ACTIVO


def test_guardar_rechaza_limite_invalido(session):
    repository = SqlLimiteParentalRepository(session)

    with pytest.raises(ValueError):
        repository.guardar(
            construir_limite(
                limite_semanal=Decimal("500000"),
                limite_mensual=Decimal("400000"),
            )
        )


def test_obtener_activo_por_dependiente(session):
    repository = SqlLimiteParentalRepository(session)
    repository.guardar(construir_limite())

    activo = repository.obtener_activo_por_dependiente(20)

    assert activo is not None
    assert activo.id_control == 1


def test_actualizar_limite_persiste_cambios(session):
    repository = SqlLimiteParentalRepository(session)
    guardado = repository.guardar(construir_limite())

    guardado.limite_semanal = Decimal("150000")
    guardado.limite_mensual = Decimal("500000")
    guardado.accion_exceso = "BLOQUEAR"
    actualizado = repository.actualizar(guardado)
    session.expire_all()

    modelo = session.get(LimiteParentalModel, guardado.id_limite)
    assert actualizado.limite_semanal == Decimal("150000")
    assert modelo.limite_mensual == Decimal("500000")
    assert modelo.accion_exceso == "BLOQUEAR"


def test_actualizar_limite_devuelve_none_si_no_existe(session):
    repository = SqlLimiteParentalRepository(session)
    limite = construir_limite(id_limite=999)

    assert repository.actualizar(limite) is None


def test_desactivar_por_control(session):
    repository = SqlLimiteParentalRepository(session)
    repository.guardar(construir_limite())

    assert repository.desactivar_por_control(1) is True
    assert repository.obtener_activo_por_dependiente(20) is None
    assert repository.obtener_por_control(1).estado == ESTADO_INACTIVO


def test_desactivar_por_control_devuelve_false_si_no_existe(session):
    repository = SqlLimiteParentalRepository(session)

    assert repository.desactivar_por_control(999) is False


def test_obtener_consumo_suma_solo_gastos_completados_del_periodo(session):
    crear_catalogo_tipos(session)
    crear_transaccion(session)
    crear_transaccion(
        session,
        monto=Decimal("50.00"),
        fecha=datetime(2026, 11, 29, 23, 59),
        id_categoria=4,
    )
    crear_transaccion(session, fecha=datetime(2026, 11, 30, 0, 0))
    crear_transaccion(session, estado="PENDIENTE", monto=Decimal("999.00"))
    crear_transaccion(session, id_tipo_transaccion=2, monto=Decimal("888.00"))
    crear_transaccion(session, id_cuenta=8, monto=Decimal("777.00"))
    session.commit()

    repository = SqlLimiteParentalRepository(session)

    total = repository.obtener_consumo(
        7,
        date(2026, 11, 23),
        date(2026, 11, 29),
    )

    assert total == Decimal("150.00")


def test_obtener_consumo_puede_filtrar_por_categoria(session):
    crear_catalogo_tipos(session)
    crear_transaccion(session)
    crear_transaccion(
        session,
        monto=Decimal("50.00"),
        fecha=datetime(2026, 11, 29, 23, 59),
        id_categoria=4,
    )
    session.commit()

    repository = SqlLimiteParentalRepository(session)

    total = repository.obtener_consumo(
        7,
        date(2026, 11, 23),
        date(2026, 11, 29),
        id_categoria=3,
    )

    assert total == Decimal("100.00")
