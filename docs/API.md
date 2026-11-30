# API de MoneBank

API REST de MoneBank para registro y autenticación de usuarios, cuentas, transacciones, ahorro, analítica, programación de ahorro, chat IA y control parental.

> La colección ejecutable (Postman) está en `docs/MoneBank.postman_collection.json`.

## Acceso

- **baseUrl**: `http://localhost:8000` (despliegue con `docker compose`).
- **Autenticación**: JWT enviado en la cabecera `Authorization: Bearer <access_token>`.
- El token se obtiene en `POST /auth/login` (campo `access_token` de la respuesta) y se copia **manualmente** en las variables de Postman `token` / `token_admin`.
- La variable `token_admin` se usa en los **5 endpoints administrativos**:
  - `GET /usuarios/`
  - `DELETE /usuarios/{id_usuario}`
  - `PUT /usuarios/{id_usuario}/bloquear`
  - `PUT /usuarios/{id_usuario}/desbloquear`
  - `POST /usuarios/{id_usuario}/restablecer-password`

## Convenciones

- El body es JSON (`Content-Type: application/json`).
- Las fechas de tipo `date` usan `YYYY-MM-DD`; los campos `datetime` usan ISO 8601.
- Cada endpoint responde con su modelo Pydantic declarado; `app/shared/responses.py` define además los envelopes `SuccessResponse` (`success`, `message`, `data`) y `ErrorResponse` para los flujos que los usan.
- Errores habituales: `400` (solicitud inválida o regla de negocio), `403` (sin permisos), `422` (validación de entrada) y `500` (error interno). También pueden presentarse `401`, `404`, `409`, `410`, `423`, `429` o `502` según el endpoint.
- **Tope monetario: 9.999.999.999,99 COP.** Todas las columnas monetarias son `Numeric(12,2)`; por eso los montos usan `max_digits=12, decimal_places=2` o validaciones `le=9999999999.99`.
- Los montos deben ser mayores a `0` cuando representan movimientos, metas, límites, mesadas o programaciones.

## Rol privado

- El rol (`id_rol`) se asigna **en el servidor** al registrar el usuario (`crear_usuario.py`): por defecto `ROL_USUARIO = 2`. No es un campo editable por API.
- `UsuarioUpdate` solo acepta `nombres`, `apellidos` y `correo`; no acepta `id_rol` ni `id_tipo_usuario`.
- La autorización se revalida contra la base de datos en cada petición: el JWT se decodifica y el usuario se consulta nuevamente antes de aplicar `require_rol` o `require_tipo_usuario`.
- El administrador puede **listar, bloquear, desbloquear y restablecer contraseña** de usuarios, pero **no cambiar roles**.

> En la tabla, `Padre` incluye también a las cuentas independientes con facultades parentales; `Padre o Hijo` incluye a cualquier usuario de la relación (con las mismas facultades parentales cuando corresponde).

## Endpoints

### General

| Método | Ruta | Body/Query | Acceso |
|---|---|---|---|
| GET | `/` | — | Público |

### Autenticación

| Método | Ruta | Body/Query | Acceso |
|---|---|---|---|
| POST | `/auth/login` | `correo`, `contrasena` | Público |
| POST | `/auth/password-recovery/request` | `correo` | Público |
| POST | `/auth/cambiar-password` | `contrasena_actual`, `contrasena_nueva` | Autenticado |
| POST | `/auth/password-recovery/confirm` | `correo`, `codigo` (6 dígitos), `nueva_contrasena` | Público |

### Usuarios

| Método | Ruta | Body/Query | Acceso |
|---|---|---|---|
| POST | `/usuarios/` | `nombres`, `apellidos`, `correo`, `contrasena`, `id_tipo_usuario` (1=PADRE, 2=HIJO, 3=INDEPENDIENTE), `es_menor`, `consentimiento_tutor` | Público |
| GET | `/usuarios/?buscar&estado&id_rol&pagina&por_pagina` | Query `buscar` (≤100), `estado`, `id_rol`, `pagina` (≥1), `por_pagina` (1-100) | Admin |
| GET | `/usuarios/{id_usuario}` | Path `id_usuario` | Autenticado |
| PUT | `/usuarios/{id_usuario}` | Path `id_usuario`; body `nombres`, `apellidos`, `correo` | Autenticado |
| DELETE | `/usuarios/{id_usuario}` | Path `id_usuario` | Admin |
| PUT | `/usuarios/{id_usuario}/bloquear` | Path `id_usuario`; body `motivo` (≤255) | Admin |
| PUT | `/usuarios/{id_usuario}/desbloquear` | Path `id_usuario` | Admin |
| POST | `/usuarios/{id_usuario}/restablecer-password` | Path `id_usuario` | Admin |

### Cuentas

| Método | Ruta | Body/Query | Acceso |
|---|---|---|---|
| POST | `/cuentas/` | `saldo`, `estado` (`ACTIVA`/`INACTIVA`), `id_usuario` | Autenticado |
| GET | `/cuentas/?usuario_id` | Query `usuario_id` | Autenticado |
| GET | `/cuentas/{id_cuenta}` | Path `id_cuenta` | Autenticado |
| PUT | `/cuentas/{id_cuenta}` | Path `id_cuenta`; body `saldo`, `estado`, `id_usuario` | Autenticado |
| DELETE | `/cuentas/{id_cuenta}` | Path `id_cuenta` | Autenticado |

### Transacciones

| Método | Ruta | Body/Query | Acceso |
|---|---|---|---|
| POST | `/transacciones/gastos` | `monto`, `fecha`, `descripcion`, `id_tipo_transaccion`, `id_cuenta`, `id_categoria`, `id_ahorro` | Autenticado |
| POST | `/transacciones/ingresos` | `monto`, `fecha`, `descripcion`, `id_tipo_transaccion`, `id_cuenta`, `id_categoria`, `id_ahorro` | Autenticado |
| GET | `/transacciones/historial` | Query `pagina`, `por_pagina`, `ordenar_por` (`fecha`/`monto`), `orden` (`asc`/`desc`), `fecha_inicio`, `fecha_fin`, `monto_min`, `monto_max`, `busqueda`, `id_tipo_transaccion`, `id_categoria` | Autenticado |
| POST | `/transacciones/ahorros` | `monto`, `fecha`, `descripcion`, `id_cuenta`, `id_ahorro` | Autenticado |
| GET | `/transacciones/categorias` | — | Autenticado |
| GET | `/transacciones/{id_transaccion}` | Path `id_transaccion` | Autenticado |
| PUT | `/transacciones/{id_transaccion}` | Path `id_transaccion`; body `monto`, `descripcion`, `id_categoria` | Autenticado |

### Ahorros

| Método | Ruta | Body/Query | Acceso |
|---|---|---|---|
| POST | `/ahorros/metas` | `nombre` (1-100), `monto_objetivo`, `saldo_inicial`, `fecha_objetivo`, `id_categoria` | Autenticado |
| GET | `/ahorros/metas` | — | Autenticado |
| GET | `/ahorros/metas/resumen` | — | Autenticado |
| GET | `/ahorros/{id_ahorro}/progreso` | Path `id_ahorro` | Autenticado |
| POST | `/ahorros/limites` | `nombre` (≤100), `monto_limite`, `periodo` (`DIARIO`/`SEMANAL`/`MENSUAL`), `id_categoria` | Autenticado |
| GET | `/ahorros/limites` | — | Autenticado |
| GET | `/ahorros/limites/alertas` | — | Autenticado |
| GET | `/ahorros/` | — | Autenticado |
| GET | `/ahorros/{id_ahorro}` | Path `id_ahorro` | Autenticado |
| PUT | `/ahorros/{id_ahorro}` | Path `id_ahorro`; body `nombre`, `monto_objetivo`, `saldo_inicial`, `ahorro_automatico`, `estado`, `id_tipo_ahorro`, `id_categoria`, `id_cuenta` | Autenticado |
| DELETE | `/ahorros/{id_ahorro}` | Path `id_ahorro` | Autenticado |

### Analítica

| Método | Ruta | Body/Query | Acceso |
|---|---|---|---|
| GET | `/analitica/transacciones/{id_transaccion}/consejo` | Path `id_transaccion` | Autenticado |
| POST | `/analitica/consejo-previo` | `monto`, `id_categoria` | Autenticado |
| GET | `/analitica/graficas` | Query `periodo` | Autenticado |
| GET | `/analitica/resumen-semanal` | Query `fecha_inicio`, `fecha_fin` | Autenticado |
| GET | `/analitica/reportes` | Query `periodo` (`mensual` por defecto), `fecha_inicio`, `fecha_fin` | Autenticado |
| GET | `/analitica/reportes/pdf` | Query `periodo`, `fecha_inicio`, `fecha_fin`; respuesta `application/pdf` | Autenticado |

### Programación de ahorro

| Método | Ruta | Body/Query | Acceso |
|---|---|---|---|
| POST | `/programacion-ahorro/` | `id_ahorro`, `monto_periodico`, `fecha_cobro`, `frecuencia` (`DIARIA`, `SEMANAL`, `QUINCENAL`, `MENSUAL`, `TRIMESTRAL`, `SEMESTRAL`, `ANUAL`), `fecha_fin` | Autenticado |
| PUT | `/programacion-ahorro/estado/{id_programacion_ahorro}` | Path `id_programacion_ahorro`; body `estado` (`ACTIVA`/`PAUSADA`/`FINALIZADA`) | Autenticado |
| PUT | `/programacion-ahorro/{id_programacion_ahorro}` | Path `id_programacion_ahorro`; body `monto_periodico`, `frecuencia` | Autenticado |
| GET | `/programacion-ahorro/` | — | Autenticado |

### Chat IA

| Método | Ruta | Body/Query | Acceso |
|---|---|---|---|
| POST | `/chat-ia/mensaje` | `mensaje` (1-2000), `historial` (máx. 50 turnos `{rol: user|model, texto}`) | Autenticado |

### Control parental: vinculación

| Método | Ruta | Body/Query | Acceso |
|---|---|---|---|
| POST | `/control-parental/vinculaciones` | `correo_hijo`, `nombre_hijo` (1-100) | Padre |
| POST | `/control-parental/vinculaciones/confirmar` | `codigo` (6 dígitos) | Padre |
| GET | `/control-parental/estado` | — | Padre o Hijo |
| GET | `/control-parental/vinculaciones` | — | Padre o Hijo |
| POST | `/control-parental/desvinculaciones` | `correo_padre` | Hijo |
| POST | `/control-parental/desvinculaciones/confirmar` | `codigo` (6 dígitos) | Hijo |

### Control parental: dashboard

| Método | Ruta | Body/Query | Acceso |
|---|---|---|---|
| GET | `/control-parental/dashboard/hijos` | — | Padre |
| GET | `/control-parental/dashboard/hijos/{id_hijo}/resumen` | Path `id_hijo` | Padre |
| GET | `/control-parental/dashboard/hijos/{id_hijo}/transacciones` | Path `id_hijo`; query `limite` (1-100, por defecto 20) | Padre |
| GET | `/control-parental/dashboard/hijos/{id_hijo}/permisos` | Path `id_hijo` | Padre |
| PUT | `/control-parental/dashboard/hijos/{id_hijo}/permisos` | Path `id_hijo`; body `permisos` (mapa `nombre_permiso` → boolean) | Padre |

### Control parental: mesadas

| Método | Ruta | Body/Query | Acceso |
|---|---|---|---|
| POST | `/control-parental/dashboard/hijos/{id_hijo}/mesada` | Path `id_hijo`; body `monto`, `frecuencia`, `fecha_inicio`, `fecha_fin` | Padre |
| GET | `/control-parental/dashboard/hijos/{id_hijo}/mesada` | Path `id_hijo` | Padre |
| POST | `/control-parental/dashboard/hijos/{id_hijo}/mesada/ejecutar` | Path `id_hijo`; query `fecha` (`YYYY-MM-DD`) | Padre |
| PUT | `/control-parental/dashboard/hijos/{id_hijo}/mesada` | Path `id_hijo`; body `monto`, `frecuencia`, `fecha_inicio`, `fecha_fin` | Padre |
| DELETE | `/control-parental/dashboard/hijos/{id_hijo}/mesada` | Path `id_hijo` | Padre |
| PATCH | `/control-parental/dashboard/hijos/{id_hijo}/mesada/estado` | Path `id_hijo`; body `estado` (`ACTIVA`/`PAUSADA`) | Padre |

### Control parental: solicitudes de gasto

| Método | Ruta | Body/Query | Acceso |
|---|---|---|---|
| POST | `/control-parental/solicitudes-gasto` | `monto`, `id_cuenta`, `id_categoria`, `descripcion` (≤255) | Hijo |
| GET | `/control-parental/solicitudes-gasto/pendientes` | Query `id_dependiente` | Padre |
| GET | `/control-parental/solicitudes-gasto/historial` | Query `id_dependiente`, `estado` | Padre o Hijo |
| POST | `/control-parental/solicitudes-gasto/{id_solicitud}/aprobar` | Path `id_solicitud` | Padre |
| POST | `/control-parental/solicitudes-gasto/{id_solicitud}/rechazar` | Path `id_solicitud` | Padre |
| GET | `/control-parental/solicitudes-gasto/{id_solicitud}` | Path `id_solicitud` | Padre o Hijo |

### Control parental: límites y alertas

| Método | Ruta | Body/Query | Acceso |
|---|---|---|---|
| GET | `/control-parental/dashboard/alertas` | — | Padre |
| GET | `/control-parental/dashboard/hijos/{id_hijo}/alertas` | Path `id_hijo` | Padre |
| GET | `/control-parental/hijos/{id_hijo}/limite` | Path `id_hijo` | Padre |
| PUT | `/control-parental/hijos/{id_hijo}/limite` | Path `id_hijo`; body `limite_semanal`, `limite_mensual`, `accion_exceso` (`BLOQUEAR`/`REQUIERE_APROBACION`), `estado` (`ACTIVO`/`INACTIVO`) | Padre |

### Control parental: dependiente

| Método | Ruta | Body/Query | Acceso |
|---|---|---|---|
| GET | `/control-parental/dependiente/panel` | — | Hijo |
| POST | `/control-parental/dependiente/solicitudes-gasto/{id_solicitud}/cancelar` | Path `id_solicitud` | Hijo |

## Mantenimiento

Hoy las migraciones son **manuales**: se parte del backup `Backend/scripts/monebank.backup`, se restaura con `pg_restore` y se valida el esquema con `Backend/app/shared/startup_checks.py` (`ejecutar_chequeo_de_arranque`), que avisa si faltan tablas, columnas o categorías del sistema.

Está contemplado automatizar el procedimiento con **copias completas semanales** y **copias diferenciales cada 3 días a partir de la copia completa**, conservando la verificación de arranque como control posterior a cada restauración.
