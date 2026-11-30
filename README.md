# MoneBank - Proyecto Bootcamp

Sistema de billetera digital con enfoque formativo orientado a la gestión y comprensión del dinero en un entorno simulado.

---

## 1️⃣ ¿Qué problema resuelve?

MoneBank es una billetera digital diseñada para jóvenes y personas sin experiencia financiera que necesitan aprender a gestionar su dinero. Muchas personas comienzan a manejar ingresos sin comprender el impacto real de sus decisiones, lo que genera hábitos financieros inadecuados.

El sistema permite simular la administración del dinero en un entorno controlado. Los usuarios pueden registrar ingresos, gastos y movimientos financieros, además de analizar el impacto de sus decisiones antes de ejecutarlas. Esto lo convierte en una herramienta de aprendizaje, no solo de gestión.

---

## 2️⃣ Usuarios principales

1. **Usuario:** Registra ingresos, gastos y movimientos, consulta su historial y analiza el impacto de sus decisiones financieras.
2. **Parental:** Supervisa y controla los movimientos financieros de usuarios menores a su cargo.
3. **Menor:** Cuenta dependiente cuyos movimientos son gestionados o supervisados por un usuario parental.
4. **Independiente:** Usuario que administra su cuenta de manera autónoma sin supervisión.
5. **Administrador del sistema:** Gestiona usuarios, supervisa el funcionamiento general del sistema y controla la configuración administrativa.

---

## 3️⃣ Funcionalidades principales

- [x] Registro e inicio de sesión mediante autenticación JWT, recuperación y cambio de contraseña.
- [x] Gestión del perfil de usuario (datos personales, apariencia y cambio de contraseña).
- [x] Gestión de cuentas y saldo interno.
- [x] Registro de ingresos, gastos y abonos a metas.
- [x] Historial de movimientos con filtros, paginación, ordenamiento y detalle.
- [x] Clasificación de movimientos por categorías.
- [x] Evaluación previa del impacto financiero de un gasto mediante IA (Gemini) y consejo financiero sobre movimientos registrados.
- [x] Dashboard con métricas, saldo, movimientos recientes, gráfica de tendencias y ahorros.
- [x] Creación y administración de metas de ahorro con seguimiento de progreso y aportes automáticos periódicos (scheduler).
- [x] Límites de gasto por categoría y alertas de presupuesto.
- [x] Control parental completo: vinculación padre-hijo, dashboard del menor, permisos, mesadas, solicitudes de gasto, límites y alertas.
- [x] Asesor de chat con IA (Gemini).
- [x] Administración de usuarios (listar, editar, bloquear, desbloquear, restablecer contraseña y eliminar).
- [x] Analítica con gráficas, resumen semanal, reportes y exportación a PDF.
- [x] Control de acceso por autenticación y rol: las rutas son privadas y `/admin` está restringido a administradores; la visibilidad de padre/hijo se resuelve en el menú y en el backend.
- [x] Límite monetario de 9.999.999.999,99 COP en todos los campos de dinero, con alerta al superarlo y validación equivalente en la API.
- [ ] Notificaciones: se contemplan para una posible versión futura (la carpeta `notification` del frontend está reservada).

> Leyenda: `[x]` implementado, `[~]` parcial / en progreso, `[ ]` planeado para versiones futuras.

El **rol (`id_rol`) es un dato privado**: lo asigna el servidor al registrar al usuario, no es editable por API (ni siquiera por un administrador) y se revalida contra la base de datos en cada petición. El frontend solo lo muestra lectura.

---

## 4️⃣ Decisiones iniciales

### Metodología de desarrollo

**Elegimos:** Scrum.

**¿Por qué?** Permite desarrollar el proyecto de forma iterativa e incremental, facilitando la entrega continua de funcionalidades, la retroalimentación constante y la adaptación a nuevos requerimientos.

### Arquitectura

#### Backend

**Elegimos:** Arquitectura Limpia (Clean Architecture) modular.

El backend se divide en módulos funcionales independientes (Autenticación, Usuarios, Cuentas, Transacciones, Ahorros, Analítica, Programación de ahorro, Control parental, Chat IA), cada uno con capas de **Presentación**, **Aplicación**, **Dominio** e **Infraestructura**. Esta separación desacopla la lógica de negocio de los detalles técnicos y facilita el mantenimiento, las pruebas y la sustitución de infraestructura.

#### Frontend

**Elegimos:** Arquitectura basada en Features.

Cada feature encapsula sus páginas, componentes, hooks, servicios y utilidades, mientras que `src/core` concentra lo compartido (cliente HTTP, rutas, contextos, constantes y utilidades) y `src/shared` los componentes, layouts y estilos reutilizables.

---

## 5️⃣ Resumen de la arquitectura

MoneBank implementa una arquitectura cliente-servidor de tres capas:

- **Frontend:** SPA en React sobre Create React App/CRA (`react-scripts`), organizada por features.
- **Backend:** API REST en FastAPI con arquitectura limpia, organizada por módulos y capas.
- **Base de datos:** PostgreSQL, persistida mediante SQLAlchemy y repositorios.
- **Proceso independiente:** scheduler con APScheduler que ejecuta los aportes programados cada 60 minutos en zona `America/Bogota`.

```text
Usuario
   │
   ▼
Frontend (React, puerto 3000)
   │ HTTP/JSON · JWT
   ▼
Backend (FastAPI, puerto 8000) ──► Scheduler (APScheduler)
   │ SQLAlchemy
   ▼
PostgreSQL (puerto 5433)
```

### Organización real del backend (`Backend/`)

```text
Backend/
├── app/
│   ├── main.py                 # 16 routers, CORS, excepciones, startup checks
│   ├── run_scheduler.py        # entrada del scheduler con APScheduler
│   ├── core/                   # configuración, BD, dependencias, seguridad
│   ├── modules/                # auth, usuario, cuenta, transaccion, ahorro,
│   │                           # analytics, programacion_ahorro,
│   │                           # control_parental, chat_ia, admin
│   └── shared/                 # excepciones, respuestas, scheduler, utilidades
├── scripts/                    # Dockerfile de BD, backup y seed de usuarios
└── tests/unit/                 # pruebas unitarias con pytest
```

Cada módulo sigue la estructura:

```text
Presentación  → Router + Controller + Schemas
Aplicación    → Use cases
Dominio       → Entities + Interfaces
Infraestructura → Models + Repositories
```

### Organización real del frontend (`Frontend/`)

```text
Frontend/
└── src/
    ├── core/      # api, routes, context, constants, hooks, utils
    ├── features/  # Home, auth, dashboard, metas, limites, transacciones,
                   # perfil, admin, controlParental, analytics, chat
    └── shared/    # components, layouts, assets, styles
```

---

## 6️⃣ Estado actual del código

### Backend (`Backend/app/`)

| Módulo | Estado | Rutas principales |
|---|---|---|
| `auth` | ✅ Implementado | `/auth/login`, recuperación y cambio de contraseña |
| `usuario` | ✅ Implementado | CRUD, bloqueo/desbloqueo y restablecimiento de contraseña |
| `cuenta` | ✅ Implementado | Creación, listado, edición y eliminación de cuentas |
| `transaccion` | ✅ Implementado | Gastos, ingresos, abonos, historial, categorías y detalle |
| `ahorro` | ✅ Implementado | Metas, límites, resumen, progreso y alertas |
| `analytics` | ✅ Implementado | Consejo IA, consejo previo, gráficas, resumen semanal y reportes PDF |
| `programacion_ahorro` | ✅ Implementado | Aportes periódicos, modificación, pausa y scheduler automático |
| `control_parental` | ✅ Implementado | 8 routers y 29 endpoints de vinculación, mesadas, solicitudes, límites, permisos y alertas |
| `chat_ia` | ✅ Implementado | `POST /chat-ia/mensaje` con Gemini |
| `admin` | ⚠️ Parcial | Modelo/repositorio de auditoría reutilizado; la gestión de usuarios vive en `usuario` |

`Backend/app/main.py` registra los 16 routers, los manejadores globales de excepciones y CORS (con el header `X-Token-Renovado`). `Backend/app/shared/startup_checks.py` valida tablas, columnas y categorías del sistema al arrancar. El scheduler corre como contenedor separado (`python -m app.run_scheduler`) y no dentro del ciclo de vida de FastAPI.

Hay **76 operaciones HTTP** documentadas en `docs/API.md` y en la colección `docs/MoneBank.postman_collection.json`. El backend cuenta con más de 700 pruebas unitarias (`pytest`).

### Frontend (`Frontend/src/`)

| Feature | Estado | Descripción |
|---|---|---|
| `Home` | ✅ Implementado | Portada, carrusel de servicios y acceso a funcionalidades |
| `auth` | ✅ Implementado | Login, registro y recuperación de contraseña |
| `dashboard` | ✅ Implementado | Saldo, KPIs, tendencias, movimientos y consejo IA al registrar gasto |
| `metas` | ✅ Implementado | Metas, abonos, programación de aportes y próxima fecha real |
| `limites` | ✅ Implementado | Límites por categoría y alertas de presupuesto |
| `transacciones` | ✅ Implementado | Historial, filtros, paginación y detalle editable |
| `perfil` | ✅ Implementado | Datos personales, seguridad y apariencia |
| `admin` | ✅ Implementado | Panel de gestión de usuarios |
| `controlParental` | ✅ Implementado | Vinculación, dashboard, mesadas, solicitudes, límites y permisos contra la API |
| `analytics` | ✅ Implementado | Gráficas, resumen semanal y reportes en PDF |
| `chat` | ✅ Implementado | Asesor IA; el historial se conserva en `localStorage` por decisión de producto |
| `notification`, `parental_control`, `saving`, `transaction` | 🚧 Reservadas | Solo `.gitkeep`; `notification` se contempla para una futura versión |

El enrutamiento (`Frontend/src/core/routes/router.jsx`) protege las rutas por autenticación y separa `/admin` del resto; `/control-parental` es privada y el tipo de usuario (padre/hijo) gobierna el menú y las acciones, con validación definitiva en el backend. El cliente HTTP usa `fetch` nativo con `REACT_APP_API_URL` (por defecto `http://localhost:8000`), token Bearer y renovación mediante `X-Token-Renovado`.

> Leyenda: ✅ implementado y funcional · ⚠️ parcial · 🚧 estructura reservada.

---

## 7️⃣ Stack tecnológico

| Componente | Tecnología |
|---|---|
| Frontend | React 18.3.1, Create React App 5 (`react-scripts`), React Router 6, Recharts, Iconify |
| Backend | FastAPI 0.137.1, Python 3.13 en Docker, Uvicorn |
| Base de datos | PostgreSQL 18 |
| ORM | SQLAlchemy 2.0 |
| Validación | Pydantic 2 y pydantic-settings |
| Autenticación | JWT (python-jose), bcrypt |
| Scheduler | APScheduler 3.11 (proceso `scheduler` en Docker) |
| IA / analítica | Google Gemini (`google-genai`) y ReportLab para PDF |
| Correo | API REST de Brevo |
| Pruebas | pytest (backend) y Jest vía `react-scripts test` (frontend) |
| Control de versiones | Git y GitHub |

---

## 8️⃣ Ejecución y documentación

### Requisitos y arranque

```bash
# 1. Copiar las plantillas de entorno y completar los valores
cp Backend/.env.example Backend/.env
cp Frontend/.env.example Frontend/.env

# 2. Levantar los cuatro servicios (db, backend, scheduler, frontend)
docker compose up --build
```

Servicios publicados: PostgreSQL en `localhost:5433`, API en `localhost:8000` (`/docs` expone Swagger), frontend en `localhost:3000`. Las rutas de `docker-compose.yml` usan `Backend/` y `Frontend/` con su casing real, por lo que el compose funciona también en sistemas sensibles a mayúsculas.

### Pruebas

```bash
cd Backend && pytest
cd Frontend && CI=true npm test -- --watchAll=false
```

### Documentación disponible

- [`docs/API.md`](docs/API.md): los 76 endpoints por módulo con cuerpos, parámetros y permisos.
- [`docs/MoneBank.postman_collection.json`](docs/MoneBank.postman_collection.json): colección ejecutable con los mismos 76 endpoints; copia manualmente `access_token` a las variables `token` y `token_admin`.
- `docs/`: diagramas de casos de uso, sistema, clases, modelo de dominio y actividades.

### Decisiones y estado de mantenimiento

- **Montos:** todas las columnas monetarias son `Numeric(12,2)`; el tope es 9.999.999.999,99 COP y está validado en el frontend (campo `max`, util `validarMonto` y alerta) y en los schemas Pydantic, de modo que un valor excesivo devuelve 422 en lugar de 500.
- **Historial del chat:** se guarda en `localStorage` (`mb_chat_historial_*`); los mensajes se envían a `/chat-ia/mensaje`. Es el comportamiento actual aceptado.
- **Rol privado:** asignado por el servidor, no editable desde la API y revalidado contra la base de datos en cada petición.
- **Migraciones:** hoy son **manuales**: se restaura `Backend/scripts/monebank.backup` con `pg_restore` y se verifica el esquema con `startup_checks.py`. Se contempla automatizarlas con **copias completas semanales** y **copias diferenciales cada 3 días a partir de la completa**.
- **Notificaciones:** contempladas para una posible futura versión; hoy solo existe la carpeta reservada en el frontend.
- **Despliegue del frontend:** el contenedor usa el servidor de desarrollo de CRA (`npm start`); no hay nginx ni se sirve `build/` como artefacto de producción.
- **Módulo `admin`:** parcial como módulo propio (auditoría y repositorio); la gestión de usuarios está resuelta en `usuario`.
- **CI y cobertura:** no hay configuración de integración continua ni reporte de cobertura versionados en el repositorio.

---

**Autores:** María Fernanda Calderón Lozano, David Santiago Camacho Cárdenas, Brayan Samuel Reyes Grimaldos, Tania Alejandra Suárez Ariza, Laura Andrea Velandia Farfán

**Fecha:** Noviembre 2026

**Bootcamp:** Arquitectura de Software - SENA

---

> *Documento en constante evolución conforme avanza el desarrollo del proyecto.*
