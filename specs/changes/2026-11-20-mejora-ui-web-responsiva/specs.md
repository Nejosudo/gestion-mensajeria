# Especificación Técnica — Mejora de Interfaz Gráfica y Adaptación Web

## 1. Título y Metadatos
- **ID / Slug:** `2026-11-20-mejora-ui-web-responsiva`
- **Fecha:** `2026-11-20`
- **Estado:** `PARTIALLY VERIFIED`
- **Solicitante / Disparador:** Usuario ("mejora la interfaz grafica y adapata mejor algunas cosas a web")
- **Alcance:** Modular (Frontend web `web/templates/index.html`, `web/static/css/styles.css`, `web/static/js/app.js`)

## 2. Solicitud en Lenguaje Natural
Mejorar la interfaz gráfica de la versión web y adaptar mejor sus interacciones y flujos al entorno web y móvil (eliminando diálogos nativos del navegador, mejorando la responsividad de tablas en móvil, agregando atajos táctiles y puliendo el acabado visual).

## 3. Comportamiento Actual y Evidencia
- **Archivos / Líneas de evidencia:**
  - `web/static/js/app.js`: Usa `confirm(...)` nativo del navegador en acciones destructivas (`deleteServicio`, `deleteCliente`, `eliminarLiquidacion`, `eliminarGasto`, `btn-eliminar-mensajero`, `btn-limpiar-turnero`).
  - `web/static/css/styles.css`: Las tablas (`.data-table`) dependen de scroll horizontal en móviles (`min-width: 560px`).
  - `web/templates/index.html`: El formulario de servicio requiere escribir manualmente el valor siempre y el turnero requiere usar el `<select>` incluso cuando ya se está viendo un mensajero.
- **Comportamiento observado:** La interfaz web funciona pero conserva patrones heredados de escritorio (diálogos `confirm()` del navegador, tablas anchas en móvil, ausencia de resumen KPI en Facturas y sin botones rápidos de acción web/táctil).

## 4. Comportamiento Deseado
1. **Modales de Confirmación Web-Nativos:** Reemplazar todos los `confirm()` del navegador por un componente modal estilizado (`confirmDialog`) con título, mensaje descriptivo, botón de cancelación y botón de acción destructiva.
2. **Tablas Responsivas Tipo Tarjeta en Móvil:** En pantallas `<= 640px`, transformar las filas de `.data-table` mediante atributos `data-label` en tarjetas apiladas legibles sin scroll horizontal forzado.
3. **Flujo Web Mejorado en Gestión y Turnero:**
   - Botón rápido en la cabecera del mensajero seleccionado para enviarlo al Turnero FIFO con un clic (`🚦 Encolar`).
   - Chips de monto rápido (`$5.000`, `$6.000`, `$8.000`, `$10.000`) en el formulario de nuevo servicio para agilizar la captura táctil y web.
   - En móvil, al seleccionar un mensajero, desplazamiento suave hacia el panel de detalle y botón rápido `↑ Lista` para volver a la lista de mensajeros.
   - Botón destacado en el Turnero para despachar al primer mensajero de la cola.
4. **Resumen Rápido en Facturas:** Tarjetas resumen compactas sobre la tabla de liquidaciones mostrando Cantidad de Liquidaciones, Total Facturado y Comisión Empresa del periodo filtrado.
5. **Acabado Visual y UX Web:**
   - Botón de mostrar/ocultar contraseña en el Login.
   - Mejor jerarquía tipográfica, sombras suaves, transiciones entre pestañas/modales y prevención de doble envío en formularios (`btnLoading`).

## 5. Metas y No-Metas
- **Metas (In Scope):**
  - Mejorar `web/templates/index.html`, `web/static/css/styles.css` y `web/static/js/app.js`.
  - Mantener 100% de compatibilidad con la API REST actual en `web/server.py` y `database/database.py`.
- **No-Metas (Out of Scope):**
  - No modificar `app.py` ni `ui/` (versión de escritorio).
  - No alterar el esquema SQLite ni endpoints existentes.

## 6. Áreas y Archivos Afectados
- `web/templates/index.html`: Ajustes de marcado para toggle de contraseña en login, chips de valor rápido, botón encolar mensajero, resumen en facturas y botón volver en móvil.
- `web/static/css/styles.css`: Refinamiento visual, animaciones suaves, estilos de chips, tarjetas resumen de facturas y conversión de tablas a tarjetas en `<= 640px`.
- `web/static/js/app.js`: Reemplazo de `confirm()` por `confirmDialog()`, atributos `data-label` en filas de tabla, lógica de chips rápidos, encolar directo, resumen de facturas y prevención de doble clic.

## 7. Skills Relevantes Seleccionadas
- `spec-first-development`: Protocolo obligatorio previo a editar código.
- `customtkinter-ui-design`: Referencia de paleta institucional (`COLORS`) y consistencia cromática (azul/naranja/verde/rojo).
- `mensajeria-domain-logic`: Preservación de flujos de servicios, turnero FIFO y liquidaciones.
- `desktop-testing-qa`: Verificación de sintaxis, pruebas HTTP existentes y revisión de activos servidos.

## 8. Plan de Implementación
1. Actualizar `web/templates/index.html` con los nuevos elementos semánticos de UX web.
2. Actualizar `web/static/css/styles.css` con el sistema visual pulido y tablas responsivas en móvil (`data-label`).
3. Actualizar `web/static/js/app.js` reemplazando `confirm()` por modales web, añadiendo chips, resumen de facturas, encolado rápido y estados de carga.
4. Ejecutar compilación de sintaxis y la suite `tests/test_web_api.py` para verificar que no haya regresiones en el servidor ni en los activos estáticos.

## 9. Criterios de Aceptación
- [ ] Cero llamadas a `window.confirm()` o `confirm(` en `web/static/js/app.js`.
- [ ] Todas las tablas principales renderizan atributos `data-label` para visualización tipo tarjeta en móviles (`<= 640px`).
- [ ] Login incluye botón funcional para alternar visibilidad de contraseña.
- [ ] Gestión incluye chips de valor rápido y botón directo para encolar al mensajero seleccionado.
- [ ] Facturas muestra el resumen de totales del periodo filtrado.
- [ ] `python -m unittest tests/test_web_api.py -v` pasa al 100% sin regresiones.

## 10. Plan de Pruebas y Verificación
- **Pruebas de compilación / estáticas:** `python -m py_compile web_app.py web/*.py tests/test_web_api.py`
- **Pruebas HTTP:** `python -m unittest tests/test_web_api.py -v`
- **Verificación de ausencia de `confirm(` nativo:** Búsqueda en `web/static/js/app.js`.

## 11. Impacto en Diseño y Accesibilidad
- **Tokens de color:** Se mantienen los tokens de `core/config.py` y `#ea580c` para Clientes con mayor contraste y legibilidad.
- **Componentes y estados:** Focus visible mejorado, estados hover/active refinados y botones táctiles cómodos.
- **Responsividad:** Tablas convertidas a tarjetas en `<= 640px`, navegación inferior fija en `<= 768px`.

## 12. Impacto en Datos, API y Compatibilidad
- **Esquema de Base de Datos:** Sin cambios.
- **Compatibilidad:** 100% compatible con la API actual.

## 13. Impacto en Seguridad, Privacidad y Permisos
- **Contraseñas / Autorización:** Sin cambios en la lógica de backend; el toggle de visibilidad en login es solo local en el input del cliente.

## 14. Riesgos y Mitigaciones
- **Riesgo:** Romper algún selector de ID esperado por `app.js` al editar `index.html`.
  - **Mitigación:** Mantener todos los IDs existentes y verificar cada enlace en `app.js`.

## 15. Dependencias y Suposiciones
- **Dependencias verificadas:** FastAPI, Uvicorn, Jinja2, Requests.

## 16. Estrategia de Rollback / Reversión
Revertir `web/templates/index.html`, `web/static/css/styles.css` y `web/static/js/app.js` mediante `git checkout -- web/templates/index.html web/static/css/styles.css web/static/js/app.js`.

---

*(Las siguientes secciones se completan después de la implementación y las pruebas)*

## 17. Resultados de la Implementación
- **Archivos editados:**
  - `web/templates/index.html`: Toggle de contraseña en login, botón móvil "Volver a la lista", botón directo "Encolar", chips de valor rápido en servicio y tarjetas resumen en Facturas.
  - `web/static/css/styles.css`: Animaciones suaves de pestañas y modales, estilos de chips rápidos, toggle de contraseña, estado de carga en botones y conversión de `.data-table` a tarjetas apiladas (`data-label`) en `<= 640px`.
  - `web/static/js/app.js`: Reemplazo completo de `confirm()` por `confirmDialog()`, atributos `data-label` en todas las tablas, lógica de chips, encolado rápido, scroll móvil fluido, resumen KPI en Facturas y protección anti doble clic `withLoading()`.
- **Archivos creados:** Ninguno.
- **Desviaciones del plan original:** Ninguna.

## 18. Resultados de la Validación
| Verificación / Prueba | Comando o Método | Resultado (`PASS`/`FAIL`/`BLOCKED`/`NOT RUN`) | Notas y Evidencia |
| :--- | :--- | :--- | :--- |
| Ausencia de `confirm()` nativo | `Select-String -Path web\static\js\app.js -Pattern "\bconfirm\("` | `PASS` | 0 coincidencias encontradas. |
| Compilación de sintaxis | `python -m py_compile web_app.py web/__init__.py web/auth.py web/server.py tests/test_web_api.py` | `PASS` | Código de salida `0`. |
| Pruebas de integración HTTP | `python -m unittest tests/test_web_api.py -v` | `PASS` | `Ran 3 tests in 1.546s — OK` (incluye verificación `200` de HTML, CSS y JS). |
| Inspección visual interactiva en navegador | Navegador desktop/móvil | `NOT RUN` | Pendiente validación visual directa por el usuario al abrir `http://127.0.0.1:8000`. |

## 19. Estado Final y Pendientes
- **Estado Final:** `PARTIALLY VERIFIED`
- **Observaciones finales:** Mejoras visuales y de adaptación web implementadas y verificadas sin regresiones en el servidor ni en los activos servidos.
