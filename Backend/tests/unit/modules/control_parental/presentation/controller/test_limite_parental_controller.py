from decimal import Decimal
from unittest.mock import Mock, patch

from app.modules.control_parental.presentation.controller.limite_parental_controller import (
    LimiteParentalController,
)
from app.modules.control_parental.presentation.schema.limite_parental_schema import (
    LimiteParentalRequest,
)


def crear_request():
    return LimiteParentalRequest(
        limite_semanal=Decimal("100000"),
        limite_mensual=Decimal("400000"),
        accion_exceso="REQUIERE_APROBACION",
    )


@patch(
    "app.modules.control_parental.presentation.controller."
    "limite_parental_controller.ConfigurarLimiteParental"
)
def test_configurar_hace_commit(mock_use_case):
    unit_of_work = Mock()
    controller = LimiteParentalController(unit_of_work)
    current_user = Mock(id_usuario=30)

    controller.configurar(current_user, 20, crear_request())

    mock_use_case.return_value.execute.assert_called_once()
    unit_of_work.commit.assert_called_once()
    unit_of_work.rollback.assert_not_called()


@patch(
    "app.modules.control_parental.presentation.controller."
    "limite_parental_controller.ConfigurarLimiteParental"
)
def test_configurar_hace_rollback_si_falla(mock_use_case):
    unit_of_work = Mock()
    controller = LimiteParentalController(unit_of_work)
    current_user = Mock(id_usuario=30)
    mock_use_case.return_value.execute.side_effect = RuntimeError("fallo")

    try:
        controller.configurar(current_user, 20, crear_request())
    except RuntimeError:
        pass

    unit_of_work.rollback.assert_called_once()
    unit_of_work.commit.assert_not_called()


@patch(
    "app.modules.control_parental.presentation.controller."
    "limite_parental_controller.ObtenerLimiteParental"
)
def test_obtener_ejecuta_use_case(mock_use_case):
    unit_of_work = Mock()
    controller = LimiteParentalController(unit_of_work)
    current_user = Mock(id_usuario=30)

    controller.obtener(current_user, 20)

    mock_use_case.return_value.execute.assert_called_once_with(30, 20)
