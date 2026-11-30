from app.core.security.roles import HIJO, TIPOS_PARENTALES
from app.shared.exceptions.common import (
    CategoriaInvalida,
    CuentaInactiva,
    CuentaNoEncontrada,
    CuentaNoPerteneceAlUsuario,
)
from app.shared.exceptions.control_parental_errors import (
    SolicitudGastoNoAutorizada,
    VinculacionNoEncontrada,
)


def validar_dependiente_con_vinculo(unit_of_work, id_usuario):
    usuario = unit_of_work.usuarios.get_by_id(id_usuario)
    if not usuario or getattr(usuario, "id_tipo_usuario", None) != HIJO:
        raise SolicitudGastoNoAutorizada(
            "El usuario autenticado no es un dependiente"
        )

    vinculo = unit_of_work.parentales.obtener_vinculo_activo_por_dependiente(
        id_usuario
    )
    if not vinculo:
        raise VinculacionNoEncontrada()

    padre = unit_of_work.usuarios.get_by_id(vinculo.id_usuario_parental)
    if (
        not padre
        or getattr(padre, "id_tipo_usuario", None) not in TIPOS_PARENTALES
    ):
        raise SolicitudGastoNoAutorizada(
            "No existe un usuario parental vinculado con el tipo correcto"
        )

    return vinculo


def validar_usuario_padre(unit_of_work, id_padre):
    usuario = unit_of_work.usuarios.get_by_id(id_padre)
    if (
        not usuario
        or getattr(usuario, "id_tipo_usuario", None) not in TIPOS_PARENTALES
    ):
        raise SolicitudGastoNoAutorizada(
            "El usuario autenticado no es un usuario parental"
        )
    return usuario


def validar_padre_vinculado(unit_of_work, id_padre, id_dependiente):
    validar_usuario_padre(unit_of_work, id_padre)
    vinculo = unit_of_work.parentales.obtener_vinculo(
        id_padre,
        id_dependiente,
    )
    if not vinculo:
        raise VinculacionNoEncontrada()
    return vinculo


def validar_cuenta_del_dependiente(unit_of_work, id_cuenta, id_dependiente):
    cuenta = unit_of_work.cuentas.get_cuenta_por_id(id_cuenta)
    if not cuenta:
        raise CuentaNoEncontrada()
    if cuenta.id_usuario != id_dependiente:
        raise CuentaNoPerteneceAlUsuario()
    if cuenta.estado != "ACTIVA":
        raise CuentaInactiva()
    return cuenta


def validar_categoria_de_gasto(unit_of_work, id_categoria):
    if not unit_of_work.transacciones.existe_categoria(id_categoria):
        raise CategoriaInvalida()
