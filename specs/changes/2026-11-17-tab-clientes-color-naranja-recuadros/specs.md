# Especificación Técnica — Cambio de Color a Naranja y Optimización con Recuadros en Gestión de Clientes

## 1. Título y Metadatos
- **ID / Slug:** `2026-11-17-tab-clientes-color-naranja-recuadros`
- **Fecha:** `2026-11-17`
- **Estado:** `READY`
- **Solicitante / Disparador:** Usuario
- **Alcance:** Modular (`ui/tabs/tab_clientes.py`, `app.py`)

## 2. Solicitud en Lenguaje Natural
"CAMBIA EL COLOR DE LA PESTAÑA DE GESTION DE CLIENTE A NARANJA Y OPTIMIZA LA VISTA DE LOS CLIENTES USA RECUADROS"

## 3. Comportamiento Actual y Evidencia
- **Archivos / Líneas de evidencia:**
  - `app.py#L160-L195`: La barra `CTkTabview` usa el color azul institucional (`COLORS["accent"]`, `#3b82f6`) de forma uniforme para todas las pestañas sin distinción temática para clientes.
  - `ui/tabs/tab_clientes.py#L20-L208`: La pestaña de clientes utiliza una tabla cruda `ttk.Treeview` (`self.tree`) dentro de `self.tabla_frame`. Todos los acentos visuales (título, botones de radio, calendarios, exportar, totales) utilizan `COLORS["accent"]` (azul).
  - La visualización de clientes en filas grises y rígidas dificulta la lectura ágil de información clave (servicios realizados, teléfonos, direcciones, último pedido) en comparación con el diseño de tarjetas del turnero en `TabGestion`.

## 4. Comportamiento Deseado
1. **Identidad Naranja en la Pestaña:**
   - En `app.py`: Cuando el usuario selecciona la pestaña "👥  Gestión de Clientes", el botón segmentado activo de dicha pestaña debe pasar dinámicamente a color naranja (`#ea580c` con hover `#c2410c`), retornando al azul institucional cuando se conmutan las demás pestañas.
   - En `tab_clientes.py`: Los elementos destacados de la pestaña (título de cabecera, radio buttons de filtros, calendarios, botón de filtro por fecha, botón exportar a Excel, contador total de servicios, panel derecho de selección y botones de grupos) deben adoptar la paleta temática naranja (`#ea580c`, `#f97316`, `#fff7ed`).
2. **Vista Optimizada con Recuadros (Cards):**
   - Sustituir la tabla plana `ttk.Treeview` por un contenedor con scroll (`CTkScrollableFrame`) con disposición de **recuadros / tarjetas** elegantes y modernas.
   - Cada recuadro debe presentar:
     - Nombre del cliente / empresa en tipografía destacada (`size=14`, `weight="bold"`).
     - Insignia (*badge*) con el volumen de servicios acumulados (`📦 X servicios`) con fondo naranja/acento.
     - Datos de contacto claros: teléfono con ícono `📞` y dirección con ícono `📍`.
     - Fecha del último pedido con ícono `🕒` o `📅`.
     - Estado de selección interactivo: al hacer clic o doble clic en el recuadro, este se selecciona/deselecciona para el panel lateral de grupos con borde naranja resaltado (`border_color="#ea580c"`, `border_width=2`, fondo suave `#fff7ed`).
     - Acciones rápidas accesibles: micro-botones o botones directos de edición (`✏️`) y eliminación (`🗑️`).
   - Los filtros por periodo (Hoy, Semana, Mes, Todo, Rango Calendario) y el buscador en tiempo real deben continuar operando con normalidad, actualizando ágilmente los recuadros.
   - La funcionalidad de exportación a Excel debe mantenerse 100% operativa, exportando la lista filtrada de clientes actual.

## 5. Metas y No-Metas
- **Metas (In Scope):**
  - Implementar conmutación dinámica del color activo del botón de pestaña a naranja en `app.py`.
  - Aplicar acentos naranja en todos los controles principales de `tab_clientes.py`.
  - Transformar el área principal de clientes de `Treeview` a un listado/grid responsivo de recuadros (`CTkFrame` interactivos con esquinas redondeadas).
  - Mantener la selección múltiple hacia el panel derecho (`self.seleccionados`), la creación de grupos y el cálculo de totales.
  - Asegurar compatibilidad con la exportación Excel (`_exportar_excel`) y los formularios modales (`FormularioCliente`).
- **No-Metas (Out of Scope):**
  - No modificar la estructura de las tablas SQLite (`Clientes`, `GruposClientes`).
  - No alterar las demás pestañas de la aplicación (`TabGestion`, `TabFacturas`, `TabFinanzas`).
  - No romper el soporte de contraseñas de seguridad de la pestaña (`tab_clientes`).

## 6. Áreas y Archivos Afectados
- `app.py`: Ajustar `_on_tab_switch` para que cuando se active "Gestión de Clientes" se aplique el color naranja en `segmented_button_selected_color`.
- `ui/tabs/tab_clientes.py`:
  - Definir constantes cromáticas naranja (`COLOR_NARANJA = "#ea580c"`, `COLOR_NARANJA_HOVER = "#c2410c"`, `COLOR_NARANJA_LIGHT = "#fff7ed"`).
  - Reemplazar `ttk.Treeview` por `ctk.CTkScrollableFrame` con recuadros interactivos.
  - Actualizar `reload_data()`, selección, filtros y exportador a Excel.

## 7. Skills Relevantes Seleccionadas
- `spec-first-development`: Cumplimiento del protocolo de especificación previa antes de editar código fuente.
- `customtkinter-ui-design`: Estandarización de componentes CustomTkinter, esquinas redondeadas, contraste y disposición espacial.
- `clientes-grupos-management`: Preservación de la lógica de clientes, filtros temporales y grupos corporativos.
- `desktop-testing-qa`: Pruebas de sintaxis con `py_compile` e inspección funcional sin entorno gráfico.

## 8. Plan de Implementación
1. Registrar la especificación en `specs/changes/2026-11-17-tab-clientes-color-naranja-recuadros/specs.md`.
2. Actualizar el índice general en `specs/README.md`.
3. Modificar `app.py`:
   - Configurar `_on_tab_switch` para colorear en naranja el botón de pestaña cuando esté en Clientes.
4. Modificar `ui/tabs/tab_clientes.py`:
   - Incorporar la paleta naranja en cabecera, filtros, calendarios y panel derecho.
   - Reemplazar `ttk.Treeview` por `CTkScrollableFrame` y construir generador/actualizador de recuadros de clientes.
   - Vincular interacción de clic en recuadros para selección múltiple / panel de grupos.
   - Adaptar `_exportar_excel`, `_abrir_formulario_editar` y `_eliminar_cliente` a la nueva estructura de recuadros.
5. Ejecutar `python -m py_compile` sobre `app.py` y `ui/tabs/tab_clientes.py`.
6. Ejecutar script de pruebas automatizadas para validar renderizado de recuadros, colores y filtros.
7. Actualizar `specs.md` con los resultados comprobados y entregar el informe final en español.

## 9. Criterios de Aceptación
- [ ] Al conmutar a la pestaña "👥  Gestión de Clientes" en `app.py`, el botón segmentado activo refleja el color naranja (`#ea580c`).
- [ ] La interfaz de `tab_clientes.py` muestra títulos, botones de filtro y paneles con acento naranja (`#ea580c`).
- [ ] Los clientes se visualizan en recuadros/tarjetas (`CTkFrame`) con esquinas redondeadas, bordes y tipografía clara.
- [ ] Cada recuadro muestra nombre, teléfono, dirección, cantidad de servicios e indicador de última fecha.
- [ ] Al seleccionar un recuadro, este destaca visualmente (fondo suave `#fff7ed` y borde naranja) y se refleja en el panel derecho de selección.
- [ ] Los filtros por fecha (Hoy, Semana, Mes, Todo, Rango) y el buscador por texto actualizan los recuadros sin errores.
- [ ] La exportación a Excel y las acciones de crear, editar y eliminar clientes funcionan correctamente.
- [ ] Compilación limpia con código de retorno 0 en todos los módulos modificados.

## 10. Plan de Pruebas y Verificación
- **Pruebas de compilación / estáticas:** `python -m py_compile app.py ui/tabs/tab_clientes.py`
- **Pruebas de lógica / datos:** Script headless para verificar creación de recuadros, actualización de etiquetas y cálculo de totales.
- **Casos de regresión a vigilar:** Persistencia de clientes seleccionados, diálogo de contraseña de pestaña y exportación de archivo Excel.

## 11. Impacto en Diseño y Accesibilidad
- **Tokens de color:** Naranja institucional `#ea580c`, hover `#c2410c`, fondo activo `#fff7ed`.
- **Componentes y estados:** `CTkFrame` con `cursor="hand2"`, hover dinámico y selección visual clara.
- **Responsividad:** Rejilla adaptable que distribuye los recuadros con pesos elásticos en el contenedor desplazable.

## 12. Impacto en Datos, API y Compatibilidad
- No se realizan cambios en la base de datos SQLite. Compatibilidad total con los métodos de `database.py`.

## 13. Impacto en Seguridad, Privacidad y Permisos
- El flujo de `_solicitar_password` con `db.get_app_password("tab_clientes")` se mantiene intacto.

## 14. Riesgos y Mitigaciones
- **Riesgo:** Pérdida de rendimiento si hay un volumen elevado de clientes.
- **Mitigación:** Reutilización/reconciliación de tarjetas en memoria con diccionario de widgets (`_client_cards`) o recreación limpia en el scrollable frame.

## 15. Dependencias y Suposiciones
- Python 3.14, CustomTkinter >= 5.2.0, openpyxl, tkcalendar.

## 16. Estrategia de Rollback / Reversión
En caso de requerirse, restaurar las versiones anteriores de `app.py` y `ui/tabs/tab_clientes.py` mediante control de versiones de Git.

---

*(Las siguientes secciones se completarán después de la implementación y las pruebas)*

## 17. Resultados de la Implementación
- **Archivos editados:** Pendiente
- **Archivos creados:** Pendiente
- **Desviaciones del plan original:** Pendiente

## 18. Resultados de la Validación
| Verificación / Prueba | Comando o Método | Resultado (`PASS`/`FAIL`/`BLOCKED`/`NOT RUN`) | Notas y Evidencia |
| :--- | :--- | :--- | :--- |
| Compilación de sintaxis | `python -m py_compile ...` | Pendiente | ... |
| Prueba de recuadros UI | Script headless | Pendiente | ... |

## 19. Estado Final y Pendientes
- **Estado Final:** `IN PROGRESS`
- **Observaciones finales:** Pendiente
