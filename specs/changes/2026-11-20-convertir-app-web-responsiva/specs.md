# Especificación Técnica — Conversión a Aplicación Web Responsiva

## 1. Título y Metadatos
- **ID / Slug:** `2026-11-20-convertir-app-web-responsiva`
- **Fecha:** `2026-11-20`
- **Estado:** `PARTIALLY VERIFIED`
- **Solicitante / Disparador:** Usuario ("convierte la app en web y hazla repunsiva")
- **Alcance:** Transversal (Nueva capa web FastAPI + Frontend HTML/CSS/JS responsivo en paralelo a la app de escritorio)

## 2. Solicitud en Lenguaje Natural
Convertir la aplicación de escritorio del Sistema de Gestión de Mensajería en una aplicación web responsiva, manteniendo intacta la aplicación de escritorio actual (CustomTkinter) y compartiendo la misma base de datos SQLite y lógica de exportación a Excel, cubriendo Login, Gestión/Turnero, Clientes/Grupos, Facturas/Excel, Finanzas y Configuración de Seguridad.

## 3. Comportamiento Actual y Evidencia
- **Archivos / Líneas de evidencia:**
  - `app.py#L20-L464`: Controlador principal en CustomTkinter con login (`_ventana_login`), 4 pestañas (`CTkTabview`) y modal de configuración de seguridad (`_real_abrir_configuracion`).
  - `database/database.py#L1-L919`: Capa de acceso a datos SQLite en `%APPDATA%\MensajeriaApp\mensajeria.db` con modo WAL y foreign keys activadas.
  - `database/exportador.py#L1-L180`: Exportación de reportes `.xlsx` con `openpyxl` (`exportar_liquidaciones`, `exportar_servicios_pendientes`).
  - `core/config.py#L4-L24`: Paleta `COLORS` y formateador `fmt_moneda`.
  - `ui/tabs/tab_gestion.py`, `ui/tabs/tab_turnero.py`, `ui/tabs/tab_clientes.py`, `ui/tabs/tab_facturas.py`, `ui/tabs/tab_finanzas.py`, `ui/modals.py`: Vistas y modales acoplados exclusivamente a Tkinter/CustomTkinter.
- **Comportamiento observado:** La aplicación solo funciona como ventana nativa de escritorio en Windows (`app.py`), sin servidor HTTP ni interfaz adaptable a navegadores móviles, tablets o pantallas pequeñas.

## 4. Comportamiento Deseado
Implementar una versión web completa y responsiva accesible desde cualquier navegador (escritorio, tablet y móvil) mediante un servidor **FastAPI** (`web_app.py` + paquete `web/`) que reutilice `database/database.py` y `database/exportador.py`, sin modificar ni romper `app.py` ni `ui/`.

El sistema web debe incluir:
1. **Pantalla de Login:** Validación contra `db.get_app_password("login")` con manejo de sesión mediante cookie `HttpOnly` firmada (HMAC).
2. **Navegación Responsiva:** Barra superior en escritorio/tablet y barra de navegación compacta/táctil en móviles para las 4 pestañas principales + botón de Configuración (protegido por contraseña operativa) y Cerrar Sesión.
3. **Pestaña 1 — Gestión de Mensajeros y Turnero:**
   - Listado y búsqueda de mensajeros (con identificativo, nombre, teléfono, estado de trabajo, días de descanso y base actual).
   - CRUD de mensajeros (crear, editar, eliminar con verificación de contraseña de pestaña si está configurada) y actualización de base de cambio.
   - Turnero FIFO integrado: ver cola ordenada, agregar mensajero a turno, despachar/avanzar turno, quitar de turno, limpiar cola.
   - Gestión de servicios pendientes del mensajero seleccionado: crear servicio (con autocompletado de clientes, valor, descripción, bono `es_bono`/`valor_bono`), editar servicio completo, eliminar servicio.
   - Previsualización y ejecución de liquidación con cálculo exacto (`subtotal`, `comision`, `aseo`, `bonos`, `neto`, `base`).
4. **Pestaña 2 — Gestión de Clientes y Grupos:**
   - Esquema visual naranja (`#ea580c`) consistente con la identidad de la pestaña en escritorio.
   - Búsqueda en tiempo real y filtros temporales (`hoy`, `semana`, `mes`, `todo`, rango personalizado).
   - Vista en recuadros/tarjetas responsivas de clientes con total de servicios, monto y acciones (crear, editar, eliminar).
   - Gestión de grupos de clientes (crear grupo, eliminar grupo, agregar/remover clientes del grupo, filtrar por grupo).
5. **Pestaña 3 — Facturas e Informes:**
   - Filtros por periodo (`hoy`, `semana`, `mes`, `todo`, fecha exacta o rango `inicio..fin`).
   - Tabla/tarjetas responsivas de liquidaciones con desglose de servicios por liquidación (modal detalle).
   - Eliminación/reversión de liquidación protegida por contraseña operativa.
   - Descarga directa en el navegador de reportes Excel `.xlsx` (liquidaciones filtradas y servicios pendientes).
6. **Pestaña 4 — Ingresos y Gastos (Finanzas):**
   - Filtros temporales (`hoy`, `semana`, `mes`, `todo`, rango de fechas).
   - Tarjetas KPI responsivas: Total Ingresos (verde), Total Gastos (rojo), Balance Neto (azul si >= 0, rojo si < 0).
   - Registro de gastos operativos y eliminación protegida por contraseña operativa.
7. **Configuración de Seguridad y Parámetros:**
   - Acceso protegido por contraseña operativa (`db.get_app_password("operativa")`).
   - Cambio de contraseña de login, contraseña operativa, contraseñas por pestaña (`tab_gestion`, `tab_clientes`, `tab_facturas`, `tab_finanzas`), porcentaje de ganancia de la empresa y valor de aseo diario.

## 5. Metas y No-Metas
- **Metas (In Scope):**
  - Crear backend FastAPI modular en `web/` y lanzador `web_app.py`.
  - Crear frontend HTML/CSS/JS moderno, limpio y 100% responsivo (móvil, tablet, escritorio) sin requerir Node.js ni paso de compilación externo.
  - Reutilizar al 100% `database/database.py` y `database/exportador.py`.
  - Mantener la aplicación de escritorio (`app.py` y `ui/`) intacta y funcional.
  - Verificar sintaxis, arranque del servidor, endpoints de API y flujos principales mediante pruebas automatizadas con `FastAPI TestClient`.
- **No-Metas (Out of Scope):**
  - No modificar ni eliminar `app.py`, `ui/`, `app.spec` ni el empaquetado PyInstaller actual.
  - No migrar de SQLite a PostgreSQL/MySQL en esta tarea.
  - No introducir dependencias de Node.js/npm/React.

## 6. Áreas y Archivos Afectados
- `web_app.py` (nuevo): Punto de entrada para iniciar el servidor web con Uvicorn.
- `web/__init__.py` (nuevo): Paquete de la aplicación web.
- `web/auth.py` (nuevo): Gestión de sesiones firmadas con HMAC, validación de contraseñas (`login`, `operativa`, por pestaña) y dependencias de autenticación FastAPI.
- `web/server.py` (nuevo): Aplicación FastAPI, rutas HTML, API REST completa para mensajeros, turnero, servicios, liquidaciones, clientes, grupos, facturas/Excel, finanzas/gastos y configuración.
- `web/templates/index.html` (nuevo): Plantilla principal SPA responsiva (Login + Shell + Vistas de las 4 pestañas + Modales).
- `web/static/css/styles.css` (nuevo): Sistema de diseño responsivo (mobile-first, breakpoints `640px`, `768px`, `1024px`), tokens de color alineados con `core/config.py`, tablas adaptables, modales y barra de navegación móvil.
- `web/static/js/app.js` (nuevo): Lógica de cliente (estado, fetch API, renderizado de vistas, autocompletado, modales, toasts, validaciones y responsividad).
- `requirements.txt` (editado): Añadir `fastapi`, `uvicorn`, `Jinja2`.
- `tests/test_web_api.py` (nuevo): Pruebas de integración headless usando `fastapi.testclient.TestClient` sobre base de datos temporal aislada.

## 7. Skills Relevantes Seleccionadas
- `spec-first-development`: Gobernanza obligatoria previa a cualquier cambio de código.
- `sqlite-data-layer`: Uso seguro de `database/database.py` con modo WAL y cierre de conexiones.
- `mensajeria-domain-logic`: Reglas de mensajeros, base, turnero FIFO, servicios, bonos y liquidaciones.
- `clientes-grupos-management`: Gestión de clientes, restricciones `UNIQUE`, filtros temporales y grupos.
- `finanzas-gastos-tracking`: Fórmulas de ingresos, gastos, balance neto y protección operativa.
- `excel-reports-export`: Generación y descarga de archivos `.xlsx` mediante `exportador.py`.
- `security-authentication`: Control multinivel (`login`, `operativa`, contraseñas por pestaña) sin exponer secretos.
- `desktop-testing-qa`: Verificación real de compilación, pruebas headless y registro honesto de resultados.

## 8. Plan de Implementación
1. Crear la estructura `web/` (`__init__.py`, `auth.py`, `server.py`) y `web_app.py`.
2. Implementar los endpoints REST en `web/server.py` cubriendo autenticación, mensajeros, turnero, servicios, liquidaciones, clientes, grupos, facturas/Excel, finanzas y configuración.
3. Diseñar e implementar `web/templates/index.html` y `web/static/css/styles.css` con diseño responsivo (desktop, tablet, mobile) usando la paleta institucional de `core/config.py` y el acento naranja en Clientes.
4. Implementar `web/static/js/app.js` conectando todas las vistas, filtros, modales, confirmación de contraseñas y descargas de Excel.
5. Actualizar `requirements.txt` con las dependencias web necesarias.
6. Crear y ejecutar `tests/test_web_api.py` (usando BD temporal para no contaminar la BD de producción) y `python -m py_compile` sobre todos los archivos nuevos y existentes.
7. Actualizar este documento `specs.md` y `specs/README.md` con los resultados reales.

## 9. Criterios de Aceptación
- [ ] El servidor web inicia correctamente con `web_app.py` / `uvicorn web.server:app` sin errores.
- [ ] El login web valida contra `db.get_app_password("login")` y bloquea el acceso a `/api/*` sin sesión válida.
- [ ] Todas las operaciones de Gestión (mensajeros, base, turnero FIFO, servicios, bonos, liquidación) funcionan vía API y UI web.
- [ ] Todas las operaciones de Clientes y Grupos (búsqueda, filtros, CRUD, grupos) funcionan vía API y UI web.
- [ ] Facturas permite filtrar, inspeccionar detalle de servicios, revertir liquidación (con clave operativa) y descargar `.xlsx` válidos.
- [ ] Finanzas muestra Ingresos, Gastos, Balance Neto y permite crear/eliminar gastos (eliminación con clave operativa).
- [ ] Configuración permite actualizar contraseñas, porcentaje empresa y valor aseo validando clave operativa.
- [ ] La interfaz es responsiva en escritorio (`>= 1024px`), tablet (`768px`) y móvil (`375px`) sin desbordamiento horizontal roto.
- [ ] La aplicación de escritorio (`app.py`) sigue compilando y sin modificaciones regresivas.

## 10. Plan de Pruebas y Verificación
- **Pruebas de compilación / estáticas:** `python -m py_compile web_app.py web/*.py app.py database/*.py`
- **Pruebas de API / lógica (Headless):** `python -m unittest tests/test_web_api.py` (usando `TestClient` y BD SQLite temporal).
- **Pruebas visuales / interacción:** Verificar en navegador o mediante inspección de respuesta HTML/CSS/viewport si está disponible.

## 11. Impacto en Diseño y Accesibilidad
- **Tokens de color:** Se reutiliza `COLORS` de `core/config.py` (`#f3f4f6`, `#ffffff`, `#3b82f6`, `#10b981`, `#ef4444`, `#f59e0b`, `#1f2937`, `#6b7280`) y `#ea580c` para la pestaña Clientes.
- **Componentes y estados:** Estados hover, focus-visible, disabled, loading en botones, modales accesibles con cierre por `Escape` y backdrop.
- **Responsividad:** Media queries y CSS Grid/Flexbox adaptables para móviles (`< 640px`), tablets (`640px-1023px`) y escritorio (`>= 1024px`).

## 12. Impacto en Datos, API y Compatibilidad
- **Esquema de Base de Datos:** Sin cambios destructivos ni nuevas columnas requeridas; usa las 9 tablas existentes en `database/database.py`.
- **Integridad referencial:** Preservada por `database.py` (`PRAGMA foreign_keys=ON;`).
- **Compatibilidad:** Totalmente compatible con los datos existentes en `%APPDATA%\MensajeriaApp\mensajeria.db`.

## 13. Impacto en Seguridad, Privacidad y Permisos
- **Contraseñas / Autorización:** Se respetan los 3 niveles (`login`, `operativa`, `tab_*`). Las sesiones usan cookie `HttpOnly` firmada con HMAC-SHA256.
- **Protección de datos:** Ningún endpoint devuelve contraseñas en texto plano; para las contraseñas por pestaña solo se retorna un booleano `configured: true/false`.

## 14. Riesgos y Mitigaciones
- **Riesgo:** Bloqueo concurrente en SQLite si múltiples peticiones escriben simultáneamente.
  - **Mitigación:** SQLite ya opera en modo WAL y se puede configurar `timeout` / manejo de errores HTTP 400/409 limpio.
- **Riesgo:** Dependencia de CDN externo para Tailwind/iconos en entornos offline.
  - **Mitigación:** Usar CSS propio autocontenido en `web/static/css/styles.css` e iconos SVG inline, sin depender de internet para funcionar.

## 15. Dependencias y Suposiciones
- **Dependencias verificadas:** Python 3.14.0, `fastapi 0.135.3`, `uvicorn 0.44.0`, `Jinja2 3.1.6`, `openpyxl 3.1.5` instalados en el entorno.
- **Suposiciones explícitas:** El servidor web se ejecutará en red local o localhost del equipo Windows donde reside la base de datos SQLite.

## 16. Estrategia de Rollback / Reversión
Eliminar la carpeta `web/`, `web_app.py`, `tests/test_web_api.py` y revertir `requirements.txt`. La aplicación de escritorio `app.py` y la base de datos no sufren alteraciones.

---

*(Las siguientes secciones se completan después de la implementación y las pruebas)*

## 17. Resultados de la Implementación
- **Archivos editados:**
  - `requirements.txt`: Añadidas dependencias `fastapi>=0.115.0`, `uvicorn>=0.30.0`, `Jinja2>=3.1.0`.
- **Archivos creados:**
  - `web_app.py`: Lanzador del servidor web Uvicorn con detección de IP local para red LAN.
  - `web/__init__.py`: Inicialización del paquete web.
  - `web/auth.py`: Sesiones HMAC-SHA256 en cookie `HttpOnly` y verificación multinivel (`login`, `operativa`, `tab_*`).
  - `web/server.py`: API REST FastAPI completa reutilizando `database/database.py` y `database/exportador.py`.
  - `web/templates/index.html`: Interfaz web SPA responsiva con Login, 4 pestañas y modales reutilizables.
  - `web/static/css/styles.css`: Hoja de estilos responsiva autocontenida (desktop, tablet, móvil con barra inferior fija).
  - `web/static/js/app.js`: Lógica cliente, gestión de estado, autocompletado, modales y descargas Excel.
  - `tests/test_web_api.py`: Suite de pruebas HTTP reales sobre BD temporal aislada.
- **Desviaciones del plan original:** En `tests/test_web_api.py` se utilizó `uvicorn.Server` + `requests.Session()` en lugar de `FastAPI TestClient` porque `httpx` no estaba instalado en el entorno; esto además permitió validar el servidor ASGI real por HTTP.

## 18. Resultados de la Validación
| Verificación / Prueba | Comando o Método | Resultado (`PASS`/`FAIL`/`BLOCKED`/`NOT RUN`) | Notas y Evidencia |
| :--- | :--- | :--- | :--- |
| Compilación de sintaxis Python | `python -m py_compile web_app.py web/__init__.py web/auth.py web/server.py tests/test_web_api.py app.py core/config.py database/database.py database/exportador.py` | `PASS` | Código de salida `0`, sin errores de sintaxis. |
| Pruebas de integración HTTP (Auth, Gestión, Turnero, Liquidaciones, Excel, Clientes, Grupos, Finanzas, Config) | `python -m unittest tests/test_web_api.py -v` | `PASS` | `Ran 3 tests in 1.604s — OK` contra servidor `uvicorn` real y BD SQLite temporal. |
| Verificación visual interactiva en navegador (desktop/tablet/móvil) | Inspección visual en navegador | `NOT RUN` | No se abrió navegador interactivo en esta sesión; la responsividad se implementó mediante media queries en `styles.css` (`1120px`, `768px`) y `viewport` móvil. |

## 19. Estado Final y Pendientes
- **Estado Final:** `PARTIALLY VERIFIED`
- **Observaciones finales:** Backend HTTP, API REST, exportación Excel y reglas de seguridad verificados con pruebas automatizadas (`PASS`). Pendiente verificación visual manual en navegador real en móvil y escritorio.
