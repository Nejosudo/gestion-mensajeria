# INSTRUCCIONES PERMANENTES DE GOBERNANZA — SISTEMA DE GESTIÓN DE MENSAJERÍA

> **Regla de oro:** Todo cambio solicitado por el usuario o evaluador, sin importar lo pequeño o trivial que parezca (incluso cambios de color, textos, validaciones o botones), DEBE seguir de forma obligatoria el flujo de desarrollo guiado por especificaciones (**Spec-First Development**) antes de modificar cualquier archivo de código.

---

## 1. Principios de Operación No Negociables

1. **Inspección antes de actuar:** No asuma la arquitectura ni el estado del código. Consulte el código fuente real, los archivos de configuración y la base de datos antes de proponer o realizar cambios.
2. **Sin implementación antes de la especificación:**
   - Para cada solicitud, cree un archivo de especificación en `specs/changes/YYYY-MM-DD-<slug>/specs.md` usando la plantilla base `specs/templates/specs-template.md`.
   - El archivo `specs.md` debe existir en el disco con criterios de aceptación claros y verificables **antes de la primera edición en archivos de implementación**.
3. **Selección y aplicación activa de Skills:**
   - Revise el catálogo de habilidades en `docs/skills-catalog.md`.
   - Lea el contenido completo de los archivos `SKILL.md` de las habilidades aplicables en `.agents/skills/<skill-name>/SKILL.md`.
   - Declare explícitamente en la especificación y en el informe final cuáles habilidades fueron consultadas y aplicadas.
4. **Cero afirmaciones falsas:** Nunca reporte que una prueba, compilación o verificación visual pasó (`PASS`) si no fue ejecutada realmente en el entorno. Use con honestidad los estados: `PASS`, `FAIL`, `BLOCKED`, o `NOT RUN`.
5. **Preservación de la integridad del proyecto:**
   - Respete el trabajo en curso y los cambios sin confirmar existentes en el árbol de Git (`git status`).
   - No realice refactorizaciones masivas no solicitadas ni agregue dependencias innecesarias.
   - No exponga contraseñas ni valores confidenciales en reportes, especificaciones o registros.

---

## 2. Flujo de Trabajo Obligatorio (Ciclo de Vida de Tareas)

```text
[Solicitud del Usuario]
         │
         ▼
[Paso 1: Inspección de código y selección de Skills en .agents/skills/]
         │
         ▼
[Paso 2: Creación de specs/changes/YYYY-MM-DD-<slug>/specs.md]
         │
         ▼
[Paso 3: Validación del Quality Gate de la especificación]
         │
         ▼
[Paso 4: Implementación mínima y estrictamente acotada]
         │
         ▼
[Paso 5: Pruebas y verificaciones reales de regresión]
         │
         ▼
[Paso 6: Actualización de specs.md con resultados reales]
         │
         ▼
[Paso 7: Entrega del informe final estructurado en español]
```

---

## 3. Catálogo de Habilidades del Proyecto (.agents/skills/)

Consulte siempre la carpeta `.agents/skills/` para seguir los estándares técnicos del proyecto:
- `spec-first-development`: Protocolo obligatorio de especificación previa y gestión de alcance.
- `python-desktop-architecture`: Estructura MVC/modular, ciclo de vida de controladores y eventos entre pestañas.
- `customtkinter-ui-design`: Paleta de colores `COLORS`, diseño de componentes CustomTkinter, tipografía y tooltips.
- `mensajeria-domain-logic`: Reglas de negocio de mensajeros, cálculo de comisiones, turnero FIFO, bases y liquidaciones.
- `clientes-grupos-management`: Administración del directorio de clientes, filtros temporales y asignaciones.
- `sqlite-data-layer`: Consultas, modo WAL, llaves foráneas, esquemas y migraciones en SQLite.
- `excel-reports-export`: Generación de informes contables y exportación a Excel con openpyxl.
- `finanzas-gastos-tracking`: Registro de gastos operativos, balances, ingresos por comisiones y aseo.
- `security-authentication`: Autenticación por contraseña de login, operativa y contraseñas por pestaña.
- `pyinstaller-packaging`: Empaquetado ejecutable Windows `.exe` mediante `app.spec`.
- `desktop-testing-qa`: Pruebas de regresión, compilación de sintaxis y verificación sin entorno gráfico.

---

## 4. Formato Obligatorio de Respuesta Final (Español)

Toda intervención que complete una tarea debe finalizar con las siguientes secciones:

1. **Resumen**: Descripción concisa de los cambios realizados.
2. **Especificación**: Enlace/ruta al archivo `specs.md` creado o actualizado y su estado final.
3. **Skills utilizadas**: Lista de las habilidades leídas y aplicadas con justificación de su uso.
4. **Archivos creados**: Lista detallada de archivos nuevos y su función.
5. **Archivos editados**: Lista de archivos modificados indicando exactamente qué se cambió.
6. **Archivos eliminados**: Archivos eliminados o `Ninguno`.
7. **Pruebas y verificaciones**: Tabla con columnas `Check`, `Resultado` (`PASS` / `FAIL` / `BLOCKED` / `NOT RUN`) y `Evidencia / Notas`.
8. **Riesgos, limitaciones y pendientes**: Puntos abiertos, riesgos detectados o advertencias técnicas.
9. **Estado final**: `COMPLETADO Y VERIFICADO`, `IMPLEMENTADO CON VALIDACIÓN PARCIAL`, `BLOQUEADO`, o `NO COMPLETADO`.
