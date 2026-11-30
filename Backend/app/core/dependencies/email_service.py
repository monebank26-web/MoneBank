import logging

import httpx

from app.core.config.settings import settings
from app.core.constants import MINUTOS_TOKEN_RECUPERACION


class EmailService:

    def _construir_correo_recuperacion(
        self,
        codigo,
        asunto,
        titulo,
        introduccion,
        instruccion,
        detalle_extra=None,
    ):
        vigencia = (
            f"Vence en {MINUTOS_TOKEN_RECUPERACION} minutos y solo puede "
            "usarse una vez."
        )

        texto = (
            f"{titulo}\n\n"
            "Hola:\n\n"
            f"{introduccion}\n\n"
            "Tu código es:\n"
            f"{codigo}\n\n"
            f"{vigencia}\n\n"
            f"{instruccion}\n"
        )

        if detalle_extra:
            texto += f"\n{detalle_extra}\n"

        texto += "\nSi no lo esperabas, ignóralo.\n"

        detalle_html = f"<p>{detalle_extra}</p>" if detalle_extra else ""
        html = (
            "<!doctype html>"
            '<html lang="es">'
            "<head>"
            '<meta charset="utf-8">'
            f"<title>{titulo}</title>"
            "</head>"
            "<body>"
            f"<h1>{titulo}</h1>"
            f"<p>{introduccion}</p>"
            "<p><strong>Tu código es:</strong></p>"
            '<p style="font-size:32px;font-weight:bold;'
            'letter-spacing:6px;">'
            f"{codigo}</p>"
            f"<p>{vigencia}</p>"
            f"<p>{instruccion}</p>"
            f"{detalle_html}"
            "<p>Si no lo esperabas, ignóralo.</p>"
            "</body></html>"
        )

        return {
            "asunto": asunto,
            "texto": texto,
            "html": html,
        }

    def _enviar_correo(self, correo, asunto, texto, html, tipo):
        logger = logging.getLogger(__name__)

        try:
            respuesta = httpx.post(
                settings.BREVO_API_URL,
                headers={
                    "accept": "application/json",
                    "api-key": settings.BREVO_API_KEY,
                    "content-type": "application/json",
                },
                json={
                    "sender": {
                        "name": settings.EMAIL_FROM_NAME,
                        "email": settings.EMAIL_FROM,
                    },
                    "to": [{"email": correo}],
                    "subject": asunto,
                    "textContent": texto,
                    "htmlContent": html,
                },
                timeout=settings.BREVO_TIMEOUT,
            )
            respuesta.raise_for_status()
            logger.info("%s enviado a %s", tipo, correo)
            return True
        except Exception as error:
            logger.error(
                "Error al enviar %s a %s: %s",
                tipo,
                correo,
                error,
            )
            return False

    def send_recovery_email(self, correo: str, codigo: str):
        instruccion = (
            "Para crear una nueva contraseña, abre MoneBank, pulsa "
            "'¿Olvidaste tu contraseña?' en el inicio de sesión y escribe "
            "tu correo y este código."
        )
        mensaje = self._construir_correo_recuperacion(
            codigo=codigo,
            asunto="MoneBank - Código de recuperación de contraseña",
            titulo="MoneBank - Recuperación de contraseña",
            introduccion=(
                "Solicitaste restablecer la contraseña de tu cuenta "
                "MoneBank."
            ),
            instruccion=instruccion,
        )

        return self._enviar_correo(
            correo=correo,
            asunto=mensaje["asunto"],
            texto=mensaje["texto"],
            html=mensaje["html"],
            tipo="código de recuperación",
        )

    def send_password_reset_by_admin(self, correo: str, codigo: str):
        instruccion = (
            "Para crear una nueva contraseña, abre MoneBank, pulsa "
            "'¿Olvidaste tu contraseña?' y luego 'Ya tengo un código' en el "
            "inicio de sesión y escribe tu correo y este código."
        )
        mensaje = self._construir_correo_recuperacion(
            codigo=codigo,
            asunto="MoneBank - Código de restablecimiento de contraseña",
            titulo="MoneBank - Restablecimiento de contraseña",
            introduccion=(
                "Un administrador inició el restablecimiento de la "
                "contraseña de tu cuenta MoneBank. Tu contraseña actual "
                "sigue funcionando hasta que uses el código."
            ),
            instruccion=instruccion,
            detalle_extra=(
                "No pidas otro código: el que recibiste ya es válido."
            ),
        )

        return self._enviar_correo(
            correo=correo,
            asunto=mensaje["asunto"],
            texto=mensaje["texto"],
            html=mensaje["html"],
            tipo="código de restablecimiento administrativo",
        )

    def send_parental_code(self, correo: str, codigo: str, operacion: str):
        titulo = f"MoneBank - Código de {operacion}"
        vigencia = "Expira en 15 minutos y solo puede usarse una vez."
        texto = f"{titulo}\n\nTu código es:\n{codigo}\n\n{vigencia}\n"
        html = (
            f"<h2>{titulo}</h2>"
            "<p>Tu código es:</p>"
            f"<h1>{codigo}</h1>"
            f"<p>{vigencia}</p>"
        )

        return self._enviar_correo(
            correo=correo,
            asunto=titulo,
            texto=texto,
            html=html,
            tipo=f"código de {operacion}",
        )


def get_email_service() -> EmailService:
    return EmailService()
