from app.modules.control_parental.application.use_cases._validaciones_solicitud_gasto import (
    validar_categoria_de_gasto,
    validar_cuenta_del_dependiente,
    validar_dependiente_con_vinculo,
)
from app.modules.control_parental.domain.entity.solicitud_gasto import SolicitudGasto
from app.shared.exceptions.control_parental_errors import (
    SolicitudGastoInvalida,
)


class CrearSolicitudGasto:

    def __init__(self, unit_of_work):
        self.unit_of_work = unit_of_work

    def execute(self, id_usuario_dependiente, datos):
        vinculo = validar_dependiente_con_vinculo(
            self.unit_of_work,
            id_usuario_dependiente,
        )
        validar_cuenta_del_dependiente(
            self.unit_of_work,
            datos["id_cuenta"],
            id_usuario_dependiente,
        )
        validar_categoria_de_gasto(
            self.unit_of_work,
            datos["id_categoria"],
        )

        solicitud = SolicitudGasto(
            id_solicitud=None,
            id_control=vinculo.id_control,
            id_usuario_dependiente=id_usuario_dependiente,
            id_usuario_parental=vinculo.id_usuario_parental,
            id_cuenta=datos["id_cuenta"],
            monto=datos["monto"],
            id_categoria=datos["id_categoria"],
            descripcion=datos.get("descripcion"),
        )

        try:
            return self.unit_of_work.solicitudes_gasto.crear(solicitud)
        except ValueError as error:
            raise SolicitudGastoInvalida(str(error))
