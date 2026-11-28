from app.core.security.roles import HIJO, PADRE, ROL_ADMIN


ESTADO_ADMINISTRADOR = "administrador"
ESTADO_PADRE = "padre"
ESTADO_HIJO = "hijo"
ESTADO_INDEPENDIENTE = "independiente"


class ObtenerEstadoControlParental:
    """Estado efectivo de la cuenta, basado en el tipo real y los vínculos."""

    def __init__(self, repository):
        self.repository = repository

    def execute(self, current_user):
        id_usuario = current_user.id_usuario
        relaciones = self.repository.listar_vinculaciones(id_usuario) or []

        es_padre = any(
            relacion.get("id_usuario_parental") == id_usuario
            for relacion in relaciones
        )
        es_hijo = any(
            relacion.get("id_usuario_dependiente") == id_usuario
            for relacion in relaciones
        )

        tipo_usuario = getattr(current_user, "id_tipo_usuario", None)

        if getattr(current_user, "id_rol", None) == ROL_ADMIN:
            estado = ESTADO_ADMINISTRADOR
        elif es_hijo or tipo_usuario == HIJO:
            estado = ESTADO_HIJO
        elif es_padre or tipo_usuario == PADRE:
            estado = ESTADO_PADRE
        else:
            estado = ESTADO_INDEPENDIENTE

        return {
            "id_tipo_usuario": tipo_usuario,
            "estado": estado,
            "es_padre": es_padre,
            "es_hijo": es_hijo,
            "puede_ver_control_parental": estado in (
                ESTADO_INDEPENDIENTE,
                ESTADO_PADRE,
            ),
        }
