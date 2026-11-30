from datetime import date, datetime
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.modules.ahorro.presentation.schema.ahorro_schema import (
    AhorroCreate,
    LimiteCreate,
    MetaCreate,
)
from app.modules.analytics.presentation.schema.consejo_previo_schema import (
    ConsejoPrevioRequest,
)
from app.modules.cuenta.presentation.schema.cuenta_schema import CuentaCreate
from app.modules.programacion_ahorro.presentation.schema.programacion_schema import (
    ModificarProgramacionRequest,
    ProgramacionCreate,
)
from app.modules.transaccion.presentation.schema.trans_schema import (
    AbonoAhorroRequest,
    GastoRequest,
    HistorialRequest,
    TransaccionUpdateRequest,
)

MAXIMO = Decimal("9999999999.99")
HOY = date(2026, 11, 30)
AHORA = datetime(2026, 11, 30, 12, 0)

CASOS = [
    (
        GastoRequest,
        lambda monto: {
            "monto": monto,
            "fecha": AHORA,
            "id_cuenta": 1,
            "id_categoria": 1,
        },
    ),
    (
        TransaccionUpdateRequest,
        lambda monto: {"monto": monto, "id_categoria": 1},
    ),
    (
        AbonoAhorroRequest,
        lambda monto: {
            "monto": monto,
            "fecha": AHORA,
            "id_cuenta": 1,
            "id_ahorro": 1,
        },
    ),
    (MetaCreate, lambda monto: {
        "nombre": "Meta", "monto_objetivo": monto,
        "fecha_objetivo": HOY, "id_categoria": 1,
    }),
    (LimiteCreate, lambda monto: {
        "monto_limite": monto, "periodo": "MENSUAL", "id_categoria": 1,
    }),
    (ProgramacionCreate, lambda monto: {
        "id_ahorro": 1, "monto_periodico": monto,
        "fecha_cobro": HOY, "frecuencia": "MENSUAL",
    }),
    (
        ModificarProgramacionRequest,
        lambda monto: {"monto_periodico": monto, "frecuencia": "MENSUAL"},
    ),
    (ConsejoPrevioRequest, lambda monto: {"monto": monto, "id_categoria": 1}),
    (
        AhorroCreate,
        lambda monto: {
            "nombre": "Ahorro", "monto_objetivo": monto, "saldo_inicial": 0,
            "ahorro_automatico": False, "estado": "ACTIVO",
            "id_tipo_ahorro": 1, "id_categoria": 1, "id_cuenta": 1,
        },
    ),
    (CuentaCreate, lambda monto: {
        "saldo": monto, "estado": "ACTIVA", "id_usuario": 1,
    }),
    (HistorialRequest, lambda monto: {"monto_max": monto}),
]


@pytest.mark.parametrize("schema, datos", CASOS, ids=lambda valor: getattr(valor, "__name__", ""))
def test_acepta_monto_en_el_limite_de_numeric_12_2(schema, datos):
    schema.model_validate(datos(MAXIMO))


@pytest.mark.parametrize("schema, datos", CASOS, ids=lambda valor: getattr(valor, "__name__", ""))
def test_rechaza_monto_mayor_al_soportado_por_la_base_de_datos(schema, datos):
    with pytest.raises(ValidationError):
        schema.model_validate(datos(Decimal("10000000000.00")))


@pytest.mark.parametrize("schema, datos", CASOS[:-3], ids=lambda valor: getattr(valor, "__name__", ""))
def test_rechaza_mas_de_dos_decimales(schema, datos):
    with pytest.raises(ValidationError):
        schema.model_validate(datos(Decimal("100.001")))
