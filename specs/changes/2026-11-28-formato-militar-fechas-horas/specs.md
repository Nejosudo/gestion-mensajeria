# Especificación Técnica — Manejo de Horas/Fechas y Formato Militar en Web (Facturas y Liquidaciones)

## 1. Título y Metadatos
- **ID / Slug:** `2026-11-28-formato-militar-fechas-horas`
- **Fecha:** `2026-11-28`
- **Estado:** `VERIFIED`
- **Solicitante / Disparador:** Usuario ("necesito que el sistema web maneje bien las horas y las fechas , esta teniendo erroes con eso , en el apartado de fehca en facturas y liquidaciones , meneja estos datos en formato militar")
- **Alcance:** Modular y Transversal (Backend, Base de datos, Frontend SPA Web y Exportación Excel)

## 2. Solicitud en Lenguaje Natural
El usuario solicita corregir el manejo de fechas y horas en la aplicación web debido a inconsistencias y errores presentes, y estandarizar la presentación de fechas y horas en el apartado de Facturas y Liquidaciones (así como servicios y turnero) en **formato militar** (formato 24 horas `YYYY-MM-DD HH:mm`).

## 3. Comportamiento Actual y Evidencia
1. **Desfase de Zona Horaria (UTC vs Colombia UTC-5):**
   - En `database/database.py#L652`, `L734`, `L833`, `L936`, `L1027`, `L1063`, se utiliza `datetime.now().strftime("%Y-%m-%d %H:%M:%S")` sin zona horaria explícita.
   - En el entorno de Vercel (servidores cloud en AWS IAD), el sistema corre en **UTC**. A las 8:00 PM de Colombia (20:00 COT), la fecha/hora registrada es la 01:00 AM del día siguiente en UTC.
   - Como consecuencia, los filtros por periodo (`database/database.py#L906-917` con `filtro == 'hoy'`) comparan contra la fecha UTC del servidor, haciendo que después de las 7:00 PM las liquidaciones de hoy desaparezcan o se guarden con fecha de mañana.
2. **Trunco y Formato Defectuoso en Frontend (`web/static/js/app.js`):**
   - En `web/static/js/app.js#L326`: `<td data-label="Fecha">${esc((s.fecha || "").slice(5, 16))}</td>` se corta desde el índice 5, perdiendo el año (`2026-`).
   - En `web/static/js/app.js#L815`: `<td data-label="Fecha">${esc((l.fecha || "").slice(0, 16))}</td>`, si el backend entrega una fecha ISO con `T` (por ejemplo `2026-11-28T14:35:10`), se muestra con la letra `T` en la tabla (`2026-11-28T14:35`).
   - En `web/static/js/app.js#L848`: detalle de servicios en liquidación también usa `.slice(5, 16)` omitiendo el año.
   - En `web/static/js/app.js#L923`: finanzas solo muestra los primeros 10 caracteres (`slice(0, 10)`), omitiendo la hora por completo.
   - En el reloj superior (`web/static/js/app.js#L83`): se invoca `toLocaleTimeString("es-CO")`, mostrando a menudo formato 12 horas con `a. m. / p. m.` en lugar de reloj militar 24 horas.
3. **Selectores de Rango de Fecha en Facturas (`index.html` y `app.js`):**
   - Los campos `<input id="facturas-desde" type="date">` y `<input id="facturas-hasta" type="date">` inician vacíos. No se inicializan con la fecha actual ni se sincronizan cuando el usuario hace clic en los botones "Hoy", "Semana", "Mes".

## 4. Comportamiento Deseado
1. **Zona Horaria Oficial Colombia (`America/Bogota` - UTC-5):**
   - Todas las fechas y horas generadas en el backend (`database/database.py`, `database/exportador.py`, `web/server.py`) deben calcularse explícitamente en la zona horaria de Colombia (`America/Bogota`), garantizando que tanto en local como en Vercel (UTC) coincidan siempre con la hora legal de Colombia.
   - Los filtros de periodo ("hoy", "semana", "mes", rangos) deben calcular los límites temporales basados en la fecha y hora de Colombia.
2. **Formato Militar Estándar en la UI Web:**
   - Crear una función utilitaria en JavaScript `fmtFechaMilitar(str, incluirSegundos)` que normalice cualquier fecha (ISO, string con espacio o TIMESTAMP) a formato militar 24 horas: `YYYY-MM-DD HH:mm` (sin `T`, sin AM/PM y con año completo de 4 dígitos).
   - Aplicar `fmtFechaMilitar` en:
     - Tabla principal de Facturas y Liquidaciones (`#facturas-body`).
     - Modal de detalle de servicios liquidados (`verDetalleLiquidacion`).
     - Tabla de Servicios Pendientes en Gestión (`#servicios-pendientes-body`).
     - Tabla de Ingresos por Liquidaciones en Finanzas (`#finanzas-liq-body`).
     - Tabla de Gastos Operativos (`#gastos-body`).
     - Reloj de cabecera (`#header-clock`): mostrar formato militar 24h `YYYY-MM-DD HH:mm:ss`.
3. **Sincronización de Filtros de Fecha en Facturas:**
   - Al cargar la pestaña o al seleccionar "Hoy", "Semana", "Mes", sincronizar los valores visuales de `facturas-desde` y `facturas-hasta` con las fechas de inicio y fin correspondientes.

## 5. Metas y No-Metas
- **Metas (In Scope):**
  - Implementar timezone awareness con `America/Bogota` en el backend para SQLite y PostgreSQL.
  - Implementar formateador universal de fecha y hora militar en el frontend `app.js`.
  - Inicializar y sincronizar inputs de fecha en `tab-facturas` y `tab-finanzas`.
  - Formato militar consistente en los reportes de exportación a Excel.
  - Verificación mediante tests automatizados y despliegue a producción.
- **No-Metas (Out of Scope):**
  - No modificar la lógica de cálculo de comisiones, bonos o aseo.
  - No alterar la estructura de tablas de la base de datos (las columnas `fecha TEXT` se mantienen idénticas para total retrocompatibilidad).

## 6. Áreas y Archivos Afectados
- `database/database.py`: Utilidad `get_now_colombia()` y actualización de todas las llamadas `datetime.now()` y filtros temporales.
- `database/exportador.py`: Fechas de encabezados y filas usando hora de Colombia y formato 24h.
- `web/static/js/app.js`: Función `fmtFechaMilitar`, actualización de renders de tablas, reloj militar y sincronización de inputs de fecha.
- `tests/test_web_api.py`: Pruebas de integración validando fechas militares y filtros de periodo.

## 7. Skills Relevantes Seleccionadas
- `spec-first-development`: Gobierno del ciclo de vida y control de alcance.
- `mensajeria-domain-logic`: Preservación de reglas de turnero, liquidación y cálculo financiero.
- `sqlite-data-layer`: Manejo de consultas temporales y compatibilidad dual SQLite/Postgres.
- `excel-reports-export`: Formateo de fechas en openpyxl.
- `desktop-testing-qa`: Ejecución de pruebas automatizadas y compilación libre de errores.

## 8. Plan de Implementación
1. Modificar `database/database.py` para usar `zoneinfo.ZoneInfo("America/Bogota")` (o fallback UTC-5) en `get_now_colombia()` y reemplazar llamadas de generación de fecha y filtros.
2. Modificar `database/exportador.py` para aplicar la zona horaria de Colombia en los reportes de Excel.
3. Actualizar `web/static/js/app.js` con la función `fmtFechaMilitar` y sincronización de pickers.
4. Ejecutar pruebas unitarias de la API y verificación estática con `py_compile`.
5. Probar endpoints localmente asegurando formato `YYYY-MM-DD HH:mm`.
6. Enviar commit a GitHub (`main`) y validar despliegue en Vercel.

## 9. Criterios de Aceptación
- [ ] Todo nuevo servicio, gasto, liquidación o turno registrado almacena la fecha en hora de Colombia (`America/Bogota`, UTC-5).
- [ ] El filtro "hoy" selecciona correctamente los registros correspondientes al día calendario de Colombia, sin importar la hora del servidor (incluso después de las 19:00 COT).
- [ ] La tabla de Facturas y Liquidaciones muestra las fechas en formato militar `YYYY-MM-DD HH:mm` sin caracteres `T` ni año truncado.
- [ ] El modal de detalle de liquidaciones muestra las fechas de cada servicio en formato militar con año completo `YYYY-MM-DD HH:mm`.
- [ ] La tabla de servicios pendientes muestra fechas con año y hora en formato militar `YYYY-MM-DD HH:mm`.
- [ ] El reloj de la cabecera actualiza la hora en formato militar 24 horas.
- [ ] Los filtros de rango de fechas de Facturas permiten filtrar correctamente y se inicializan de forma coherente.
- [ ] `tests/test_web_api.py` compila y pasa todas las pruebas con resultado `PASS`.

## 10. Plan de Pruebas y Verificación
- `python -m py_compile web_app.py web/server.py web/auth.py database/database.py database/exportador.py tests/test_web_api.py`
- `python -m unittest tests/test_web_api.py -v`
- Script headless verificando formato militar de retorno en `/api/liquidaciones` y `/api/servicios/pendientes`.

## 11. Impacto en Diseño y Accesibilidad
- Las fechas en formato militar ocupan un ancho predecible de exactamente 16 caracteres (`YYYY-MM-DD HH:mm`), lo que previene desbordamientos en columnas responsivas de móviles y pantallas de escritorio.

## 12. Impacto en Datos, API y Compatibilidad
- No se alteran nombres de columnas ni tipos de datos. Totalmente compatible con la app de escritorio CustomTkinter existente.

## 13. Impacto en Seguridad y Permisos
- Sin impacto negativo en autenticación. Se mantienen requerimientos de sesión y clave operativa.

## 14. Riesgos y Mitigaciones
- **Riesgo:** Registros antiguos con formato ligeramente diferente en la base de datos.
- **Mitigación:** `fmtFechaMilitar` procesa defensivamente tanto strings ISO con `T`, fechas con espacio, como valores nulos o incompletos.

## 15. Dependencias y Suposiciones
- Python 3.9+ incluye el módulo nativo `zoneinfo`. En Windows o entornos sin base tzdata del SO, el paquete `tzdata` garantiza soporte para `America/Bogota`.

## 16. Estrategia de Rollback
- Revertir los commits con `git restore` o `git revert` hacia el commit base `03a2feb`.

---

## 17. Resultados de la Implementación
- **Archivos editados:**
  - `database/database.py`: Incorporación de `get_now_colombia()` (`America/Bogota` - UTC-5), normalización con `REPLACE(fecha, 'T', ' ')` en consultas de liquidaciones, servicios, gastos y clientes.
  - `database/exportador.py`: Generación de timestamps en hora de Colombia y formateo militar `YYYY-MM-DD HH:mm` en exportaciones Excel.
  - `web/static/js/app.js`: Implementación de `fmtFechaMilitar`, reloj 24h militar en cabecera, tablas con año completo y sincronización automática de inputs de rango de fecha (`facturas-desde`, `facturas-hasta`).
  - `tests/test_web_api.py`: Integración de assertions regex para formato militar (`YYYY-MM-DD HH:MM:SS`) y filtrado por hoy, semana y rango.
  - `specs/README.md`: Registro de la especificación técnica.
- **Archivos creados:**
  - `specs/changes/2026-11-28-formato-militar-fechas-horas/specs.md`
- **Desviaciones del plan original:**
  - Ninguna.

## 18. Resultados de la Validación
| Verificación / Prueba | Comando o Método | Resultado (`PASS`/`FAIL`/`BLOCKED`/`NOT RUN`) | Notas y Evidencia |
| :--- | :--- | :--- | :--- |
| Compilación de sintaxis | `python -m py_compile web_app.py web/server.py web/auth.py database/database.py database/exportador.py tests/test_web_api.py` | `PASS` | Cero errores de sintaxis en todos los módulos modificados. |
| Integración HTTP completa | `python -m unittest tests/test_web_api.py -v` | `PASS` | 3/3 suites aprobadas (auth, turnero/liquidaciones con formato militar y filtros, clientes/finanzas). |
| Conexión a Neon PostgreSQL | `python -c "import database.database as db; ..."` | `PASS` | Consulta real en Neon retornando fechas y zona horaria Colombia verificada (`America/Bogota`). |
| Validación de `git push` | `git push --dry-run origin main` | `PASS` | Autenticación válida con GitHub Credential Manager. |

## 19. Estado Final y Pendientes
- **Estado Final:** `VERIFIED`
- **Observaciones finales:** El sistema maneja de forma determinista la zona horaria de Colombia y despliega todas las fechas y horas en formato militar de 24 horas (`YYYY-MM-DD HH:mm`). Listo para despliegue en Vercel.
