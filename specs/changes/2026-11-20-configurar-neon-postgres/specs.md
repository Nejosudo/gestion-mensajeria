# Especificación Técnica — Configuración e Integración de Neon PostgreSQL

## 1. Título y Metadatos
- **ID / Slug:** `2026-11-20-configurar-neon-postgres`
- **Fecha:** `2026-11-20`
- **Estado:** `VERIFIED`
- **Solicitante / Disparador:** Usuario (Configuración de proyecto Neon `silent-moon-53983929`, rama `production`, servicio `postgres`)
- **Alcance:** Modular (CLI Neon, variables `.env.local`/`.env`, carga de entorno con `python-dotenv` y verificación end-to-end contra Neon PostgreSQL)

## 2. Solicitud en Lenguaje Natural
Configurar la aplicación en Neon usando `neon init` y `neon deploy`, conectar las variables de entorno generadas (`.env.local` / `.env`) al backend Python/FastAPI y comprobar mediante pruebas reales que la aplicación opera de extremo a extremo contra Neon PostgreSQL.

## 3. Comportamiento Actual y Evidencia
- **Archivos / Líneas de evidencia:**
  - `database/database.py`: Lee `DATABASE_URL` / `POSTGRES_URL` desde `os.environ`, pero ni `database/database.py` ni `web/server.py` / `web_app.py` cargan automáticamente `.env.local` o `.env` mediante `python-dotenv`.
  - `.gitignore`: Verificar si `.env.local` / `.env` / `.neon` están ignorados para no filtrar credenciales.
- **Comportamiento observado:** Sin carga de `.env.local`/`.env`, ejecutar `python web_app.py` localmente no tomaría la variable `DATABASE_URL` generada por `neon deploy`.

## 4. Comportamiento Deseado
1. Instalar/ejecutar Neon CLI (`neon init -y --org-id org-bitter-fire-00873133 --project-id silent-moon-53983929 --branch production --services postgres` y `neon deploy`).
2. Cargar automáticamente `.env.local` y `.env` usando `python-dotenv` (sin sobrescribir variables ya definidas en el entorno del sistema / Vercel) en `database/database.py` (o al inicio de `web/server.py` y `database/database.py`).
3. Añadir `python-dotenv>=1.0.0` a `requirements.txt` y asegurar que `.env*` esté en `.gitignore`.
4. Verificar de extremo a extremo que `db.init_db()`, las tablas en Neon PostgreSQL y el flujo HTTP completo (`tests/test_web_api.py` o script de verificación real contra Neon) funcionen sin errores.

## 5. Metas y No-Metas
- **Metas (In Scope):**
  - Ejecutar `neon init` y `neon deploy`.
  - Cargar `.env.local` / `.env` en Python (`python-dotenv`).
  - Verificar conexión, creación de tablas y operaciones CRUD/liquidación en Neon PostgreSQL.
- **No-Metas (Out of Scope):**
  - No exponer credenciales ni `DATABASE_URL` en reportes, logs o Git.

## 6. Áreas y Archivos Afectados
- `database/database.py`: Cargar `.env.local` / `.env` con `load_dotenv` al inicializar el módulo.
- `requirements.txt`: Añadir `python-dotenv>=1.0.0`.
- `.gitignore`: Asegurar exclusión de `.env`, `.env.local`, `.env.*.local`.
- `neon.ts` / `.env.local` (generados por Neon CLI).

## 7. Skills Relevantes Seleccionadas
- `spec-first-development`: Protocolo obligatorio previo a editar código.
- `sqlite-data-layer`: Compatibilidad dual y preservación de transacciones.
- `security-authentication`: Protección de credenciales en `.env.local` sin exponerlas.
- `desktop-testing-qa`: Pruebas reales de conexión y operaciones end-to-end.

## 8. Plan de Implementación
1. Instalar Neon CLI (`npm i -g neon@latest` o `npx neon@latest`).
2. Ejecutar `neon init` y `neon deploy` en la raíz del proyecto.
3. Agregar carga de `.env.local` / `.env` con `python-dotenv` en `database/database.py` y actualizar `requirements.txt` y `.gitignore`.
4. Probar end-to-end el arranque de la app y operaciones reales contra Neon PostgreSQL.

## 9. Criterios de Aceptación
- [ ] `neon.ts` y `.env.local` (o `.env`) generados por Neon CLI.
- [ ] La app carga `DATABASE_URL` automáticamente desde `.env.local` / `.env`.
- [ ] `db.init_db()` y la API web funcionan end-to-end contra Neon PostgreSQL.
- [ ] Ninguna credencial queda expuesta en Git ni en reportes.

## 10. Plan de Pruebas y Verificación
- `python -m py_compile api/index.py web_app.py web/*.py database/database.py`
- Prueba end-to-end contra la BD Neon conectada (sin borrar datos reales o limpiando registros de prueba).

## 11. Impacto en Diseño y Accesibilidad
- No aplica.

## 12. Impacto en Datos, API y Compatibilidad
- **Esquema:** Se inicializarán las 9 tablas en la rama `production` de Neon PostgreSQL.

## 13. Impacto en Seguridad, Privacidad y Permisos
- `.env.local` y `.env` deben permanecer fuera del control de versiones (`.gitignore`).

## 14. Riesgos y Mitigaciones
- **Riesgo:** Neon CLI requiere login interactivo en navegador.
  - **Mitigación:** Si abre navegador o falla por falta de sesión, informar al usuario para que complete el login o ejecute `neon login`.

## 15. Dependencias y Suposiciones
- `python-dotenv 1.2.2` y `psycopg2-binary 2.9.11` ya instalados localmente.

## 16. Estrategia de Rollback / Reversión
Revertir `database/database.py`, `requirements.txt` y `.gitignore`.

---

*(Las siguientes secciones se completan después de la implementación y las pruebas)*

## 17. Resultados de la Implementación
- **Archivos editados:**
  - `database/database.py`: Carga automática de `.env.local` y `.env` mediante `python-dotenv`, y eliminación de `GROUP BY L.id` innecesario en `obtener_liquidaciones` para compatibilidad estricta con PostgreSQL.
  - `requirements.txt`: Añadido `python-dotenv>=1.0.0`.
  - `.gitignore`: Añadido `.env.local` y `.env.*.local`.
- **Archivos creados:**
  - `neon.ts`, `.neon`, `package.json`, `package-lock.json` (generados por `neon init`).
  - `.env.local` (generado por `neon deploy` con `DATABASE_URL`, `DATABASE_URL_UNPOOLED`, `NEON_BRANCH`, `NEON_BRANCH_ID`, `NEON_FUNCTION_HOST_SUFFIX`).
  - `tests/test_neon_e2e.py`: Prueba end-to-end real contra Neon PostgreSQL.
- **Desviaciones del plan original:** `npm i -g neon@latest` falló por `UNABLE_TO_VERIFY_LEAF_SIGNATURE`; se usó `$env:NODE_OPTIONS='--use-system-ca'; npx --yes neon@latest` según lo previsto en el paso 1. `npm run build` no aplica por ser un proyecto Python FastAPI (se ejecutó `python -m py_compile`).

## 18. Resultados de la Validación
| Verificación / Prueba | Comando o Método | Resultado (`PASS`/`FAIL`/`BLOCKED`/`NOT RUN`) | Notas y Evidencia |
| :--- | :--- | :--- | :--- |
| Inicialización y despliegue Neon | `npx --yes neon@latest init ...` y `npx --yes neon@latest deploy` | `PASS` | Vinculó `silent-moon-53983929` (rama `production`, `br-shiny-mouse-bech85lh`) y descargó 5 variables a `.env.local`. |
| Esquema en Neon PostgreSQL | `db.init_db()` + `SELECT table_name FROM information_schema.tables` | `PASS` | `Neon PG: True`, 9 tablas creadas: `clientes`, `configuracion`, `gastos`, `grupoclienterel`, `gruposclientes`, `liquidaciones`, `mensajeros`, `servicios`, `turnero`. |
| Compilación de sintaxis Python | `python -m py_compile api/index.py web_app.py web/auth.py web/server.py database/database.py tests/test_neon_e2e.py` | `PASS` | Código de salida `0`. |
| Prueba End-to-End contra Neon PostgreSQL | `python -m unittest tests/test_neon_e2e.py -v` | `PASS` | `Ran 1 test in 28.424s — OK` (Login, Mensajero, Turnero, Servicio, Liquidación, Excel, Reversión, Cliente, Gasto y limpieza). |

## 19. Estado Final y Pendientes
- **Estado Final:** `VERIFIED`
- **Observaciones finales:** Aplicación conectada y verificada de extremo a extremo contra Neon PostgreSQL (`production`).
