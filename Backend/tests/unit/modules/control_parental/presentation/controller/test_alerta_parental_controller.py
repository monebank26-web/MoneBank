from unittest.mock import Mock, patch

from app.modules.control_parental.presentation.controller.alerta_parental_controller import (
    AlertaParentalController,
)


@patch(
    "app.modules.control_parental.presentation.controller."
    "alerta_parental_controller.ObtenerAlertasParentales"
)
def test_obtener_alertas_ejecuta_use_case(mock_use_case):
    unit_of_work = Mock()
    controller = AlertaParentalController(unit_of_work)
    current_user = Mock(id_usuario=30)
    esperado = [{"tipo_alerta": "SOLICITUD_PENDIENTE"}]
    mock_use_case.return_value.execute.return_value = esperado

    resultado = controller.obtener_alertas(current_user)

    mock_use_case.assert_called_once_with(unit_of_work)
    mock_use_case.return_value.execute.assert_called_once_with(30, None)
    assert resultado is esperado


@patch(
    "app.modules.control_parental.presentation.controller."
    "alerta_parental_controller.ObtenerAlertasParentales"
)
def test_obtener_alertas_de_hijo_ejecuta_use_case(mock_use_case):
    unit_of_work = Mock()
    controller = AlertaParentalController(unit_of_work)
    current_user = Mock(id_usuario=30)

    controller.obtener_alertas(current_user, 20)

    mock_use_case.return_value.execute.assert_called_once_with(30, 20)
