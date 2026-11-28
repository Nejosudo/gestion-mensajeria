# Especificación Técnica — Adaptación Visual de App Móvil (Flet) a Web Responsiva para PC

## 1. Título y Metadatos
- **ID / Slug:** `2026-11-20-adaptar-ui-mobile-flet-a-web`
- **Fecha:** `2026-11-20`
- **Estado:** `PARTIALLY VERIFIED`
- **Solicitante / Disparador:** Usuario ("C:\Users\ASUS\Documents\soft creados\mobil mensajeria , leee ese que ya esta la interfaz en mobil y adaptalo a web y hazlo repunsivo para pc")
- **Alcance:** Modular (Adaptación visual y funcional del frontend web `web/templates/index.html`, `web/static/css/styles.css`, `web/static/js/app.js` tomando como referencia la app móvil Flet en `mobil mensajeria/gestion-mensajeria/mobile/`)

## 2. Solicitud en Lenguaje Natural
Leer la interfaz móvil existente en `C:\Users\ASUS\Documents\soft creados\mobil mensajeria` (implementada en Flet), adaptar su estética, flujo, paleta de colores (modo claro y oscuro) y tarjetas a la aplicación web, haciéndola completamente responsiva para PC, tablet y móvil.

## 3. Comportamiento Actual y Evidencia
- **Referencia móvil inspeccionada:**
  - `mobil mensajeria/gestion-mensajeria/mobile/config.py#L6-L48`: Define `COLORS_LIGHT` (`#f4f7f6`, `#3a86ff`, `#27ae60`, `#e74c3c`, `#2d3436`) y `COLORS_DARK` (`#121212`, `#1e1e1e`, `#2c2c2c`, `#3a86ff`, `#2ecc71`, `#e0e0e0`) con `aplicar_tema()`.
  - `mobil mensajeria/gestion-mensajeria/mobile/main.py#L93-L160`: Barra superior con título de sección y botón de cambio de tema Claro/Oscuro, y barra inferior (`NavigationBar`) con 4 destinos (`Gestión`, `Clientes`, `Facturas`, `Finanzas`).
  - `mobil mensajeria/gestion-mensajeria/mobile/views/login_view.py#L41-L105`: Pantalla de login con avatar circular azul brillante (`90x90`, `📦`), título "Sistema de Mensajería", subtítulo "Gestión y Liquidación", y card redondeado "🔐 Acceso restringido".
  - `mobil mensajeria/gestion-mensajeria/mobile/views/finanzas_view.py#L31-L88`: Tabs de filtro temporal, 3 tarjetas KPI (`📈 Ingresos`, `📉 Gastos`, `💵 Neto`) y cuadro **"Desglose de Ingresos"**.
- **Comportamiento actual en web:** La web usa únicamente tema claro genérico y diseño de login rojo heredado de `app.py` (CustomTkinter), sin el tema oscuro ni la estética de tarjetas del proyecto móvil.

## 4. Comportamiento Deseado
1. **Identidad Visual Fiel a la App Móvil + Soporte Tema Claro/Oscuro:**
   - Adoptar las paletas `COLORS_LIGHT` y `COLORS_DARK` de `mobile/config.py` mediante variables CSS (`:root` y `[data-theme="dark"]`).
   - Añadir botón de alternancia Claro/Oscuro (`🌙` / `☀️`) en el header, persistiendo la preferencia en `localStorage`.
2. **Login Adaptado de `login_view.py`:**
   - Avatar circular azul (`#3a86ff`) con sombra difusa y emoji `📦`, título "Sistema de Mensajería", subtítulo "Gestión y Liquidación", card elevado con "🔐 Acceso restringido", campo con toggle `👁️` y botón azul "Entrar".
3. **Navegación Dual (Móvil + PC Responsiva):**
   - En móvil (`<= 768px`): Header limpio con título dinámico de sección + barra inferior fija tipo `NavigationBar` con indicador suave.
   - En PC (`> 768px`): Header completo con navegación horizontal, reloj en vivo, selector de tema, configuración y logout; layout ancho (`max-width: 1560px`) con grillas multi-columna (3 columnas en Gestión, grilla fluida de tarjetas en Clientes, 3 KPIs + 2 columnas en Finanzas).
4. **Tarjetas de Mensajeros y Desglose de Ingresos en Finanzas:**
   - Tarjetas de mensajeros con avatar circular con `#identificativo`, nombre, teléfono y conteo de pendientes.
   - En Finanzas, incluir el cuadro **"Desglose de Ingresos"** (Subtotal Comisiones, Descuentos Aseo, Bonos Pagados y Total Ingresos Netos) replicando `finanzas_view.py`.

## 5. Metas y No-Metas
- **Metas (In Scope):**
  - Adaptar `web/templates/index.html`, `web/static/css/styles.css` y `web/static/js/app.js` al diseño de la app móvil Flet con responsividad completa para PC.
  - Mantener intacta la API FastAPI (`web/server.py`), la app de escritorio (`app.py`) y la base de datos SQLite.
- **No-Metas (Out of Scope):**
  - No modificar archivos dentro de `C:\Users\ASUS\Documents\soft creados\mobil mensajeria`.
  - No cambiar rutas de API ni esquema de SQLite.

## 6. Áreas y Archivos Afectados
- `web/templates/index.html`: Botón de tema Claro/Oscuro en header, estructura de Login estilo móvil, cuadro "Desglose de Ingresos" en Finanzas.
- `web/static/css/styles.css`: Variables CSS Light + Dark (`COLORS_LIGHT` / `COLORS_DARK`), Login con avatar circular azul, avatares en tarjetas de mensajeros y clientes, estilos responsivos para móvil y PC.
- `web/static/js/app.js`: Toggle de tema con persistencia en `localStorage`, renderizado de avatares en tarjetas de mensajeros, cálculo y renderizado del "Desglose de Ingresos" en Finanzas.

## 7. Skills Relevantes Seleccionadas
- `spec-first-development`: Protocolo obligatorio previo a editar código.
- `mensajeria-domain-logic`: Consistencia de métricas y cálculos en Gestión y Finanzas.
- `finanzas-gastos-tracking`: Desglose exacto de ingresos (comisión, aseo, bonos) y balance neto.
- `desktop-testing-qa`: Verificación de sintaxis y pruebas HTTP de regresión.

## 8. Plan de Implementación
1. Actualizar `web/templates/index.html` con el nuevo Login, botón de tema en Header y cuadro "Desglose de Ingresos" en Finanzas.
2. Actualizar `web/static/css/styles.css` con las paletas `COLORS_LIGHT` y `COLORS_DARK` de `mobile/config.py`, estilos de Login móvil, avatares y responsividad PC/tablet/móvil.
3. Actualizar `web/static/js/app.js` con la lógica de tema oscuro/claro, avatares en mensajeros y desglose de ingresos en Finanzas.
4. Ejecutar `python -m py_compile` y `python -m unittest tests/test_web_api.py -v`.

## 9. Criterios de Aceptación
- [ ] Tema Claro y Tema Oscuro conmutables desde el botón `🌙 / ☀️` usando los colores de `mobile/config.py`.
- [ ] Login visualmente alineado con `mobile/views/login_view.py` (avatar circular azul `📦`, título, card).
- [ ] Finanzas muestra el cuadro "Desglose de Ingresos" con Comisiones, Aseo, Bonos y Total Ingresos.
- [ ] Interfaz responsiva verificada para móvil (`<= 768px`) y PC (`>= 1024px`).
- [ ] `python -m unittest tests/test_web_api.py -v` pasa al 100%.

## 10. Plan de Pruebas y Verificación
- **Pruebas de compilación:** `python -m py_compile web_app.py web/*.py tests/test_web_api.py`
- **Pruebas HTTP:** `python -m unittest tests/test_web_api.py -v`

## 11. Impacto en Diseño y Accesibilidad
- **Tokens de color:** Basados en `COLORS_LIGHT` y `COLORS_DARK` de `mobile/config.py` (`#3a86ff`, `#27ae60`, `#2ecc71`, `#e74c3c`, `#f39c12`).
- **Responsividad:** Mobile-first con barra inferior en móvil y layout multi-columna ancho en PC.

## 12. Impacto en Datos, API y Compatibilidad
- Sin cambios en BD ni API.

## 13. Impacto en Seguridad, Privacidad y Permisos
- Sin cambios en seguridad; preferencia de tema almacenada únicamente en `localStorage` del navegador.

## 14. Riesgos y Mitigaciones
- **Riesgo:** Contraste insuficiente en modo oscuro en algún texto o badge.
  - **Mitigación:** Definir variables semánticas para fondos de badges, inputs y bordes en `[data-theme="dark"]`.

## 15. Dependencias y Suposiciones
- Ninguna dependencia nueva requerida.

## 16. Estrategia de Rollback / Reversión
Revertir `web/templates/index.html`, `web/static/css/styles.css` y `web/static/js/app.js`.

---

*(Las siguientes secciones se completan después de la implementación y las pruebas)*

## 17. Resultados de la Implementación
- **Archivos editados:**
  - `web/templates/index.html`: Login estilo `login_view.py` (avatar circular azul `📦`, subtítulo "Gestión y Liquidación"), botón `#btn-theme-toggle` en header y tarjeta "Desglose de Ingresos" en Finanzas.
  - `web/static/css/styles.css`: Paletas `COLORS_LIGHT` y `COLORS_DARK` de `mobile/config.py`, estilos de Login móvil, `.mensajero-avatar` circular y `.desglose-grid` responsivo.
  - `web/static/js/app.js`: Alternancia Claro/Oscuro persistida en `localStorage`, avatares en tarjetas de mensajeros y cálculo de "Desglose de Ingresos".
- **Archivos creados:** `specs/changes/2026-11-20-adaptar-ui-mobile-flet-a-web/specs.md`.
- **Desviaciones del plan original:** Ninguna.

## 18. Resultados de la Validación
| Verificación / Prueba | Comando o Método | Resultado (`PASS`/`FAIL`/`BLOCKED`/`NOT RUN`) | Notas y Evidencia |
| :--- | :--- | :--- | :--- |
| Compilación de sintaxis | `python -m py_compile web_app.py web/__init__.py web/auth.py web/server.py tests/test_web_api.py` | `PASS` | Código de salida `0`. |
| Pruebas de integración HTTP | `python -m unittest tests/test_web_api.py -v` | `PASS` | `Ran 3 tests in 1.898s — OK` (HTML, CSS, JS y endpoints API). |
| Inspección visual interactiva en navegador (PC/móvil) | Navegador web | `NOT RUN` | Pendiente revisión visual directa por el usuario tras recargar la página. |

## 19. Estado Final y Pendientes
- **Estado Final:** `PARTIALLY VERIFIED`
- **Observaciones finales:** Interfaz móvil Flet adaptada a web con modo Claro/Oscuro y diseño responsivo para PC.
