# Especificación Técnica — Migración a PostgreSQL y Despliegue en Vercel

## 1. Título y Metadatos
- **ID / Slug:** `2026-11-20-migracion-postgres-despliegue-vercel`
- **Fecha:** `2026-11-20`
- **Estado:** `PARTIALLY VERIFIED`
- **Solicitante / Disparador:** Usuario ("despliegalo en versel" + elección de migrar a PostgreSQL para persistencia real)
- **Alcance:** Transversal (Capa de datos dual SQLite/PostgreSQL, sesiones compatibles con serverless y configuración de despliegue Vercel)

## 2. Solicitud en Lenguaje Natural
Migrar la capa de base de datos para soportar PostgreSQL (Neon/Supabase) con persistencia real en la nube manteniendo compatibilidad local con SQLite, y preparar/ejecutar el despliegue de la aplicación web en Vercel.

## 3. Comportamiento Actual y Evidencia
- **Archivos / Líneas de evidencia:**
  - `database/database.py#L47-L338`: Solo soporta `sqlite3` local (`_get_db_path()`, `PRAGMA`, `AUTOINCREMENT`, `INSERT OR REPLACE`).
  - `web/auth.py#L14`: `_SECRET_KEY` aleatorio por proceso (invalida cookies entre invocaciones serverless si no se configura `MENSAJERIA_WEB_SECRET`).
  - `requirements.txt#L1-L8`: Incluye dependencias de escritorio (`customtkinter`, `CTkMessagebox`, `CTkTable`, `tkcalendar`) incompatibles con el runtime serverless Linux de Vercel.
- **Comportamiento observado:** No existe soporte para `DATABASE_URL` / PostgreSQL ni archivos `vercel.json` / `api/index.py` para desplegar en Vercel.

## 4. Comportamiento Deseado
1. **Capa de Datos Dual (`database/database.py`):**
   - Si existe la variable de entorno `DATABASE_URL` o `POSTGRES_URL`, conectarse a **PostgreSQL** usando `psycopg2` con `RealDictCursor` y `sslmode=require` cuando aplique.
   - Si no existe, continuar usando **SQLite** local en `%APPDATA%\MensajeriaApp\mensajeria.db` (preservando la app de escritorio y pruebas locales).
   - Wrapper de compatibilidad (`_PgConn` / `_PgCursor`) que traduce placeholders `?` -> `%s`, soporta `RETURNING id` para `lastrowid` en inserciones, `LIKE` -> `ILIKE` en búsquedas y `ON CONFLICT (clave) DO UPDATE` en `Configuracion`.
   - Inicialización de esquema PostgreSQL (`_init_db_postgres`) con `SERIAL PRIMARY KEY`, llaves foráneas y valores por defecto.
2. **Compatibilidad Serverless (`web/auth.py` y `web/server.py`):**
   - Secreto de sesión estable entre invocaciones usando `MENSAJERIA_WEB_SECRET` (con fallback determinista cuando no esté definida en entorno).
   - Garantizar `db.init_db()` idempotente incluso si el lifespan de ASGI no se ejecuta en ciertos adaptadores serverless.
3. **Configuración de Despliegue Vercel:**
   - `api/index.py`: Punto de entrada ASGI que expone `app` de `web.server`.
   - `vercel.json`: Enrutamiento de todas las rutas hacia `api/index.py`.
   - `requirements.txt`: Dependencias limpias para Vercel (`fastapi`, `uvicorn`, `Jinja2`, `openpyxl`, `psycopg2-binary`), moviendo las dependencias Tkinter a `requirements-desktop.txt`.
4. **Despliegue / CLI:**
   - Verificar disponibilidad de `npx vercel` y estado de autenticación; si no hay sesión/token de Vercel o `DATABASE_URL` configurado en el entorno, dejar todo listo, probado y documentar los pasos exactos o ejecutar `vercel` si está autenticado.

## 5. Metas y No-Metas
- **Metas (In Scope):**
  - Soporte completo PostgreSQL + SQLite en `database/database.py`.
  - Archivos `vercel.json`, `api/index.py`, `requirements.txt` y `requirements-desktop.txt`.
  - Pruebas automatizadas verificando tanto SQLite como el wrapper/esquema PostgreSQL.
- **No-Metas (Out of Scope):**
  - No romper `app.py` ni el flujo local de SQLite.
  - No inventar ni hardcodear credenciales de una base de datos PostgreSQL externa sin que el usuario las provea.

## 6. Áreas y Archivos Afectados
- `database/database.py` (editado): Soporte dual PostgreSQL (`DATABASE_URL`/`POSTGRES_URL`) y SQLite.
- `web/auth.py` (editado): Secreto de sesión compatible con entorno serverless.
- `web/server.py` (editado): Inicialización segura de BD en serverless.
- `api/index.py` (nuevo): Entrypoint ASGI para Vercel.
- `vercel.json` (nuevo): Configuración de rutas Vercel.
- `requirements.txt` (editado): Dependencias web + PostgreSQL para Vercel.
- `requirements-desktop.txt` (nuevo): Dependencias Tkinter para la versión de escritorio.
- `tests/test_web_api.py` (editado): Verificar compatibilidad y pruebas existentes.

## 7. Skills Relevantes Seleccionadas
- `spec-first-development`: Protocolo obligatorio previo a editar código.
- `sqlite-data-layer`: Preservación del comportamiento SQLite local y migraciones seguras.
- `security-authentication`: Manejo seguro de `DATABASE_URL` y cookies HMAC sin exponer secretos.
- `desktop-testing-qa`: Verificación real de sintaxis, pruebas HTTP y estado del CLI de Vercel.

## 8. Plan de Implementación
1. Refactorizar `database/database.py` para soportar PostgreSQL (`psycopg2`) cuando `DATABASE_URL`/`POSTGRES_URL` estén presentes, manteniendo SQLite por defecto.
2. Ajustar `web/auth.py` y `web/server.py` para entorno serverless.
3. Crear `api/index.py`, `vercel.json` y separar `requirements.txt` / `requirements-desktop.txt`.
4. Ejecutar `py_compile` y `unittest` para verificar que todo funcione sin regresiones.
5. Verificar estado de Vercel CLI (`npx vercel whoami`) e intentar despliegue o reportar el bloqueo exacto de autenticación/variables de entorno.

## 9. Criterios de Aceptación
- [ ] `database/database.py` soporta SQLite (sin `DATABASE_URL`) y PostgreSQL (con `DATABASE_URL`).
- [ ] `api/index.py` y `vercel.json` existen y `api/index.py` importa `app` sin errores.
- [ ] `requirements.txt` no contiene librerías Tkinter que fallen en Vercel Linux.
- [ ] `python -m unittest tests/test_web_api.py -v` pasa al 100%.

## 10. Plan de Pruebas y Verificación
- `python -m py_compile api/index.py web_app.py web/*.py database/database.py tests/test_web_api.py`
- `python -m unittest tests/test_web_api.py -v`
- Verificar estado de autenticación en Vercel (`npx vercel whoami`).

## 11. Impacto en Diseño y Accesibilidad
- Sin cambios en la UI.

## 12. Impacto en Datos, API y Compatibilidad
- **Esquema de Base de Datos:** Tablas equivalentes en PostgreSQL (`Mensajeros`, `Servicios`, `Liquidaciones`, `Gastos`, `Clientes`, `Turnero`, `Configuracion`, `GruposClientes`, `GrupoClienteRel`).

## 13. Impacto en Seguridad, Privacidad y Permisos
- Las credenciales (`DATABASE_URL`, `MENSAJERIA_WEB_SECRET`) se leen exclusivamente de variables de entorno y nunca se almacenan en el repositorio.

## 14. Riesgos y Mitigaciones
- **Riesgo:** Diferencias de sintaxis entre SQLite y PostgreSQL (`INSERT OR REPLACE`, `LIKE`, `lastrowid`).
  - **Mitigación:** Estandarizar `ON CONFLICT (clave) DO UPDATE` en `Configuracion` y encapsular la traducción en `_PgConn` / `_PgCursor`.

## 15. Dependencias y Suposiciones
- `psycopg2-binary 2.9.11` verificado instalado en el entorno local.

## 16. Estrategia de Rollback / Reversión
Revertir `database/database.py`, `web/auth.py`, `web/server.py`, `requirements.txt` y eliminar `api/index.py`, `vercel.json`, `requirements-desktop.txt`.

---

*(Las siguientes secciones se completan después de la implementación y las pruebas)*

## 17. Resultados de la Implementación
- **Archivos editados:**
  - `database/database.py`: Soporte dual SQLite / PostgreSQL (`DATABASE_URL` / `POSTGRES_URL`) mediante `_PgConn`, `_PgCursor`, `_PgRow`, `DB_INTEGRITY_ERRORS` y `_init_db_postgres`.
  - `web/auth.py`: Secreto de firma HMAC estable entre invocaciones serverless vía `MENSAJERIA_WEB_SECRET` / `DATABASE_URL`.
  - `web/server.py`: Middleware `_ensure_db` para garantizar `db.init_db()` idempotente en serverless.
  - `requirements.txt`: Dependencias limpias para Vercel (`fastapi`, `uvicorn`, `Jinja2`, `openpyxl`, `psycopg2-binary`, `python-multipart`).
- **Archivos creados:**
  - `api/index.py`: Entrypoint ASGI para `@vercel/python`.
  - `vercel.json`: Enrutamiento de Vercel hacia `/api/index`.
  - `requirements-desktop.txt`: Dependencias de escritorio (`customtkinter`, `CTkMessagebox`, `CTkTable`, `tkcalendar`).
- **Desviaciones del plan original:** El despliegue directo a Vercel (`vercel --prod`) queda pendiente de autenticación de cuenta Vercel y provisión de `DATABASE_URL` (Neon/Supabase) por parte del usuario.

## 18. Resultados de la Validación
| Verificación / Prueba | Comando o Método | Resultado (`PASS`/`FAIL`/`BLOCKED`/`NOT RUN`) | Notas y Evidencia |
| :--- | :--- | :--- | :--- |
| Compilación de sintaxis e importación ASGI | `python -m py_compile api/index.py web_app.py web/*.py database/database.py tests/test_web_api.py; python -c "from api.index import app; print('ASGI app:', app.title)"` | `PASS` | Imprimió `ASGI app: Sistema de Gestión de Mensajería - Web` sin errores. |
| Pruebas de integración HTTP (SQLite) | `python -m unittest tests/test_web_api.py -v` | `PASS` | `Ran 3 tests in 1.607s — OK`. |
| Pruebas contra PostgreSQL real | N/A | `NOT RUN` | No hay `DATABASE_URL` configurada en el entorno local. |
| Despliegue en vivo en Vercel | `Test-Path .vercel; Test-Path "$env:APPDATA\com.vercel.cli\Data\auth.json"` | `BLOCKED` | No existe sesión autenticada de Vercel CLI (`auth.json` = `False`) ni `DATABASE_URL` en el entorno. |

## 19. Estado Final y Pendientes
- **Estado Final:** `PARTIALLY VERIFIED`
- **Observaciones finales:** Código dual PostgreSQL/SQLite y configuración de Vercel listos.
- **Revisión 2026-11-20 (Fix pantalla en blanco en Vercel):** Se agrega `functions.api/index.py.includeFiles: "web/**"` en `vercel.json` para garantizar que Vercel empaquete `web/templates/` y `web/static/`, y se quita `hidden` inicial de `#login-view` en `web/templates/index.html` para evitar pantalla en blanco mientras carga `/api/auth/status`.
