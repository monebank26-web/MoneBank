from app.modules.control_parental.application.use_cases._validaciones_solicitud_gasto import (
    validar_padre_vinculado,
)


class ObtenerLimiteParental:

    def __init__(self, unit_of_work):
        self.unit_of_work = unit_of_work

    def execute(self, id_padre, id_hijo):
        vinculo = validar_padre_vinculado(
            self.unit_of_work,
            id_padre,
            id_hijo,
        )
        return self.unit_of_work.limites_parentales.obtener_por_control(
            vinculo.id_control
        )
