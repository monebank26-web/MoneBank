from unittest.mock import Mock, patch

from app.modules.control_parental.presentation.controller.solicitud_gasto_controller import (
    SolicitudGastoController,
)


@patch(
    "app.modules.control_parental.presentation.controller."
    "solicitud_gasto_controller.AprobarSolicitudGasto"
)
def test_aprobar_solicitud_ejecuta_use_case_y_confirma(mock_use_case):
    unit_of_work = Mock()
    controller = SolicitudGastoController(unit_of_work)
    current_user = Mock(id_usuario=30)
    esperado = {"id_solicitud": 1}
    mock_use_case.return_value.execute.return_value = esperado

    resultado = controller.aprobar_solicitud(1, current_user)

    mock_use_case.assert_called_once_with(unit_of_work)
    mock_use_case.return_value.execute.assert_called_once_with(1, 30)
    unit_of_work.commit.assert_called_once()
    assert resultado is esperado


@patch(
    "app.modules.control_parental.presentation.controller."
    "solicitud_gasto_controller.RechazarSolicitudGasto"
)
def test_rechazar_solicitud_ejecuta_use_case_y_confirma(mock_use_case):
    unit_of_work = Mock()
    controller = SolicitudGastoController(unit_of_work)
    current_user = Mock(id_usuario=30)
    esperado = {"id_solicitud": 1}
    mock_use_case.return_value.execute.return_value = esperado

    resultado = controller.rechazar_solicitud(1, current_user)

    mock_use_case.assert_called_once_with(unit_of_work)
    mock_use_case.return_value.execute.assert_called_once_with(1, 30)
    unit_of_work.commit.assert_called_once()
    assert resultado is esperado


@patch(
    "app.modules.control_parental.presentation.controller."
    "solicitud_gasto_controller.ObtenerHistorialSolicitudesGasto"
)
def test_obtener_historial_ejecuta_use_case(mock_use_case):
    unit_of_work = Mock()
    controller = SolicitudGastoController(unit_of_work)
    current_user = Mock(id_usuario=20)
    esperado = [{"id_solicitud": 1}]
    mock_use_case.return_value.execute.return_value = esperado

    resultado = controller.obtener_historial(
        current_user,
        id_dependiente=20,
        estado="APROBADA",
    )

    mock_use_case.assert_called_once_with(unit_of_work)
    mock_use_case.return_value.execute.assert_called_once_with(
        current_user,
        20,
        "APROBADA",
    )
    assert resultado is esperado
