from unittest.mock import Mock, patch

from app.modules.control_parental.presentation.controller.control_parental_dependiente_controller import (
    ControlParentalDependienteController,
)


@patch(
    "app.modules.control_parental.presentation.controller."
    "control_parental_dependiente_controller.ObtenerPanelDependiente"
)
def test_obtener_panel_ejecuta_use_case(mock_use_case):
    unit_of_work = Mock()
    controller = ControlParentalDependienteController(unit_of_work)
    current_user = Mock(id_usuario=20)

    resultado = controller.obtener_panel(current_user)

    mock_use_case.return_value.execute.assert_called_once_with(20)
    assert resultado is mock_use_case.return_value.execute.return_value


@patch(
    "app.modules.control_parental.presentation.controller."
    "control_parental_dependiente_controller.CancelarSolicitudGasto"
)
def test_cancelar_hace_commit(mock_use_case):
    unit_of_work = Mock()
    controller = ControlParentalDependienteController(unit_of_work)
    current_user = Mock(id_usuario=20)

    controller.cancelar_solicitud(current_user, 5)

    mock_use_case.return_value.execute.assert_called_once_with(5, 20)
    unit_of_work.commit.assert_called_once()
    unit_of_work.rollback.assert_not_called()


@patch(
    "app.modules.control_parental.presentation.controller."
    "control_parental_dependiente_controller.CancelarSolicitudGasto"
)
def test_cancelar_hace_rollback_si_falla(mock_use_case):
    unit_of_work = Mock()
    controller = ControlParentalDependienteController(unit_of_work)
    current_user = Mock(id_usuario=20)
    mock_use_case.return_value.execute.side_effect = RuntimeError("fallo")

    try:
        controller.cancelar_solicitud(current_user, 5)
    except RuntimeError:
        pass

    unit_of_work.rollback.assert_called_once()
    unit_of_work.commit.assert_not_called()
