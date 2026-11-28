ROL_ADMIN = 1
ROL_USUARIO = 2

PADRE = 1
HIJO = 2
INDEPENDIENTE = 3

# Una cuenta independiente también puede supervisar cuentas dependientes.
TIPOS_PARENTALES = (PADRE, INDEPENDIENTE)

# Tipos desde los que se puede crear una cuenta dependiente al vincular.
TIPOS_VINCULABLES_COMO_HIJO = (HIJO, INDEPENDIENTE)