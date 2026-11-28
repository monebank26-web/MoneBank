from app.modules.control_parental.application.use_cases._validaciones_solicitud_gasto import (
    validar_dependiente_con_vinculo,
)


class ObtenerPanelDependiente:

    def __init__(self, unit_of_work):
        self.unit_of_work = unit_of_work

    def execute(self, id_dependiente):
        vinculo = validar_dependiente_con_vinculo(
            self.unit_of_work,
            id_dependiente,
        )
        padre = self.unit_of_work.usuarios.get_by_id(
            vinculo.id_usuario_parental
        )
        padre_nombre = None
        if padre:
            padre_nombre = (
                f"{getattr(padre, 'nombres', '')} "
                f"{getattr(padre, 'apellidos', '')}"
            ).strip() or None

        return {
            "id_control": vinculo.id_control,
            "padre_nombre": padre_nombre,
            "limite": self.unit_of_work.limites_parentales.obtener_por_control(
                vinculo.id_control
            ),
            "permisos": self.unit_of_work.parentales.listar_permisos(
                vinculo.id_control
            ),
            "solicitudes_pendientes": (
                self.unit_of_work.solicitudes_gasto
                .listar_pendientes_por_dependiente(id_dependiente)
            ),
        }
