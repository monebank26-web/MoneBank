from unittest.mock import Mock, patch

from app.core.config.settings import settings
from app.core.constants import MINUTOS_TOKEN_RECUPERACION
from app.core.dependencies.email_service import EmailService


def respuesta_exitosa():
    respuesta = Mock()
    respuesta.raise_for_status.return_value = None
    return respuesta


@patch("app.core.dependencies.email_service.httpx.post")
def test_envia_correo_de_restablecimiento_administrativo(mock_post):
    mock_post.return_value = respuesta_exitosa()

    resultado = EmailService().send_password_reset_by_admin(
        "usuario@test.com",
        "654321",
    )

    assert resultado is True
    mock_post.assert_called_once()
    args, kwargs = mock_post.call_args
    assert args[0] == settings.BREVO_API_URL
    assert kwargs["headers"]["api-key"] == settings.BREVO_API_KEY
    assert kwargs["timeout"] == settings.BREVO_TIMEOUT

    payload = kwargs["json"]
    assert payload["sender"] == {
        "name": settings.EMAIL_FROM_NAME,
        "email": settings.EMAIL_FROM,
    }
    assert payload["to"] == [{"email": "usuario@test.com"}]
    assert "restablecimiento" in payload["subject"].lower()

    texto = payload["textContent"]
    html = payload["htmlContent"]

    assert "un administrador inició el restablecimiento" in texto.lower()
    assert "tu contraseña actual sigue funcionando" in texto.lower()
    assert "Tu código es:" in texto
    assert "654321" in texto
    assert f"Vence en {MINUTOS_TOKEN_RECUPERACION} minutos" in texto
    assert "solo puede usarse una vez" in texto.lower()
    assert (
        "Para crear una nueva contraseña, abre MoneBank, pulsa "
        "'¿Olvidaste tu contraseña?' y luego 'Ya tengo un código' en el "
        "inicio de sesión y escribe tu correo y este código."
    ) in texto
    assert "No pidas otro código: el que recibiste ya es válido." in texto
    assert "Si no lo esperabas, ignóralo." in texto

    assert '<html lang="es">' in html
    assert "<title>MoneBank - Restablecimiento de contraseña</title>" in html
    assert "654321" in html
    assert "No pidas otro código" in html

    for contenido in (texto.lower(), html.lower()):
        assert "http" not in contenido
        assert "enlace" not in contenido
        assert "token" not in contenido


@patch(
    "app.core.dependencies.email_service.httpx.post",
    side_effect=Exception("Brevo no disponible"),
)
def test_fallo_al_enviar_correo_administrativo_devuelve_false(mock_post):
    resultado = EmailService().send_password_reset_by_admin(
        "usuario@test.com",
        "654321",
    )

    assert resultado is False


@patch("app.core.dependencies.email_service.httpx.post")
def test_respuesta_http_de_brevo_con_error_devuelve_false(mock_post):
    respuesta = Mock()
    respuesta.raise_for_status.side_effect = Exception("401 Unauthorized")
    mock_post.return_value = respuesta

    resultado = EmailService().send_recovery_email(
        "usuario@test.com",
        "000042",
    )

    assert resultado is False
    respuesta.raise_for_status.assert_called_once()


@patch("app.core.dependencies.email_service.httpx.post")
def test_envia_correo_de_recuperacion_con_codigo_sin_url(mock_post):
    mock_post.return_value = respuesta_exitosa()

    resultado = EmailService().send_recovery_email(
        "usuario@test.com",
        "000042",
    )

    assert resultado is True
    payload = mock_post.call_args.kwargs["json"]

    assert payload["to"] == [{"email": "usuario@test.com"}]
    assert payload["subject"] == "MoneBank - Código de recuperación de contraseña"

    texto = payload["textContent"]
    html = payload["htmlContent"]

    assert '<html lang="es">' in html
    assert "<title>MoneBank - Recuperación de contraseña</title>" in html
    assert "Tu código es:" in texto
    assert "000042" in texto
    assert "000042" in html
    assert f"Vence en {MINUTOS_TOKEN_RECUPERACION} minutos" in texto
    assert "solo puede usarse una vez" in texto.lower()
    assert (
        "Para crear una nueva contraseña, abre MoneBank, pulsa "
        "'¿Olvidaste tu contraseña?' en el inicio de sesión y escribe "
        "tu correo y este código."
    ) in texto
    assert "Si no lo esperabas, ignóralo." in texto

    for contenido in (texto.lower(), html.lower()):
        assert "http" not in contenido
        assert "enlace" not in contenido
        assert "token" not in contenido


@patch("app.core.dependencies.email_service.httpx.post")
def test_envia_codigo_de_vinculacion_parental(mock_post):
    mock_post.return_value = respuesta_exitosa()

    resultado = EmailService().send_parental_code(
        "padre@test.com",
        "123456",
        "vinculación parental",
    )

    assert resultado is True
    payload = mock_post.call_args.kwargs["json"]
    assert payload["to"] == [{"email": "padre@test.com"}]
    assert payload["subject"] == "MoneBank - Código de vinculación parental"
    assert "123456" in payload["textContent"]
    assert "123456" in payload["htmlContent"]
    assert (
        "Expira en 15 minutos y solo puede usarse una vez."
        in payload["textContent"]
    )
