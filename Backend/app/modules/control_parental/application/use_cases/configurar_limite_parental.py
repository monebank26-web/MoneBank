from app.modules.control_parental.application.use_cases._validaciones_solicitud_gasto import (
    validar_padre_vinculado,
)
from app.modules.control_parental.domain.entity.limite_parental import (
    LimiteParental,
)
from app.shared.exceptions.control_parental_errors import (
    LimiteParentalInvalido,
)


class ConfigurarLimiteParental:

    def __init__(self, unit_of_work):
        self.unit_of_work = unit_of_work

    def execute(self, id_padre, id_hijo, datos):
        vinculo = validar_padre_vinculado(
            self.unit_of_work,
            id_padre,
            id_hijo,
        )

        try:
            limite = LimiteParental(
                id_limite=None,
                id_control=vinculo.id_control,
                id_usuario_dependiente=vinculo.id_usuario_dependiente,
                id_usuario_parental=id_padre,
                limite_semanal=datos["limite_semanal"],
                limite_mensual=datos["limite_mensual"],
                accion_exceso=datos["accion_exceso"],
                estado=datos["estado"],
            ).validar()
        except ValueError as error:
            raise LimiteParentalInvalido(str(error)) from error

        existente = self.unit_of_work.limites_parentales.obtener_por_control(
            vinculo.id_control
        )

        if existente:
            limite.id_limite = existente.id_limite
            return self.unit_of_work.limites_parentales.actualizar(limite)

        return self.unit_of_work.limites_parentales.guardar(limite)
