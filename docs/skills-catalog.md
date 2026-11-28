# Catálogo de Habilidades del Proyecto — Sistema de Gestión de Mensajería

Este catálogo indexa todas las habilidades de ingeniería creadas para el proyecto `gestion-mensajeria`. Cada habilidad cuenta con su propio paquete instructivo en `.agents/skills/<nombre>/SKILL.md`.

---

## 1. Mapa de Habilidades del Proyecto

| Nombre de la Skill | Ubicación | Disparadores / Cuándo Usar | Tareas de Ejemplo |
| :--- | :--- | :--- | :--- |
| **`spec-first-development`** | `.agents/skills/spec-first-development/SKILL.md` | **Obligatorio al inicio de cualquier tarea** solicitada por el usuario o evaluador, sin excepción. | Redactar especificación previa en `specs/changes/`, definir criterios de aceptación y coordinar el flujo. |
| **`python-desktop-architecture`**| `.agents/skills/python-desktop-architecture/SKILL.md` | Al crear nuevas vistas, refactorizar módulos, coordinar eventos entre pestañas o ciclo de vida. | Añadir un nuevo método al mediador `App`, gestionar eventos de refresco cruzado entre pestañas. |
| **`customtkinter-ui-design`** | `.agents/skills/customtkinter-ui-design/SKILL.md` | Al modificar colores, fuentes, botones, modales, tooltips, layouts o estilos de `ttk.Treeview`. | Cambiar el color de un botón a tono institucional, ajustar un espaciado, añadir tooltip con `CTkToolTip`. |
| **`mensajeria-domain-logic`** | `.agents/skills/mensajeria-domain-logic/SKILL.md` | Al cambiar o auditar cálculos de liquidaciones, turnero FIFO, comisiones, aseo o bases de mensajeros. | Ajustar la fórmula de ganancia neta, modificar la lógica de inserción a la cola de turnos. |
| **`clientes-grupos-management`** | `.agents/skills/clientes-grupos-management/SKILL.md` | Al modificar el directorio de clientes, filtros temporales, autocompletado en servicios o agrupaciones. | Añadir campo de contacto secundario, mejorar el debounce del buscador de clientes en `tab_clientes`. |
| **`sqlite-data-layer`** | `.agents/skills/sqlite-data-layer/SKILL.md` | Al crear o modificar tablas, columnas, índices, transacciones o diagnosticar la base de datos SQLite. | Agregar una nueva columna con migración idempotente en `init_db()`, revisar consultas en modo WAL. |
| **`excel-reports-export`** | `.agents/skills/excel-reports-export/SKILL.md` | Al crear o modificar reportes en formato Excel `.xlsx` utilizando `openpyxl`. | Agregar una columna de resumen al reporte de liquidaciones, formatear celdas monetarias en Excel. |
| **`finanzas-gastos-tracking`** | `.agents/skills/finanzas-gastos-tracking/SKILL.md` | Al modificar el control de gastos operativos, balances netos o filtros contables en `tab_finanzas`. | Añadir una nueva categoría de gastos, ajustar el cálculo del balance general consolidado. |
| **`security-authentication`** | `.agents/skills/security-authentication/SKILL.md` | Al modificar ventanas de login, modales de contraseña, contraseñas operativas o por pestaña. | Proteger un botón sensible con `pedir_contrasena`, ajustar la vista de configuración de seguridad. |
| **`pyinstaller-packaging`** | `.agents/skills/pyinstaller-packaging/SKILL.md` | Al generar el binario ejecutable Windows (`GestionMensajeria.exe`), actualizar `app.spec` o assets. | Recompilar el `.exe`, verificar inclusión de assets de CustomTkinter y CTkMessagebox. |
| **`desktop-testing-qa`** | `.agents/skills/desktop-testing-qa/SKILL.md` | En la etapa de verificación de cualquier cambio: compilación sintáctica, tests headless y regresión. | Ejecutar `py_compile`, validar respuestas de SQLite con `check_db.py`, verificar checklist visual. |

---

## 2. Cobertura de Dominios del Proyecto

```mermaid
flowchart TD
    Req["Solicitud de Cambio"] --> SF["spec-first-development"]
    SF --> Arch["python-desktop-architecture"]
    
    Arch --> UI["customtkinter-ui-design"]
    Arch --> Sec["security-authentication"]
    
    Arch --> Dom["mensajeria-domain-logic"]
    Arch --> Cli["clientes-grupos-management"]
    Arch --> Fin["finanzas-gastos-tracking"]
    
    Dom --> DB["sqlite-data-layer"]
    Cli --> DB
    Fin --> DB
    
    Dom --> Rep["excel-reports-export"]
    Fin --> Rep
    
    DB --> QA["desktop-testing-qa"]
    UI --> QA
    
    QA --> Pack["pyinstaller-packaging"]
```

---

## 3. Guía de Selección para Desarrolladores y Agentes

Para cualquier cambio solicitado:
1. **Comience siempre por `spec-first-development`** para generar el documento `specs.md`.
2. Identifique el componente visual con `customtkinter-ui-design` o la lógica de negocio con `mensajeria-domain-logic` / `clientes-grupos-management` / `finanzas-gastos-tracking`.
3. Si requiere persistencia, consulte `sqlite-data-layer`.
4. Si involucra permisos o eliminación, aplique `security-authentication`.
5. Valide todos los cambios con `desktop-testing-qa`.
6. Si se solicita distribución final, invoque `pyinstaller-packaging`.
