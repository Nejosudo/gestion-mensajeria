# Especificación Técnica — Bootstrap Inicial de Gobernanza, Auditoría y Sistema de Skills

## 1. Título y Metadatos
- **ID / Slug:** `2026-11-02-bootstrap-governance-audit`
- **Fecha:** `2026-11-02`
- **Estado:** `VERIFIED`
- **Solicitante / Disparador:** Usuario / Master Prompt de Antigravity (`ANTIGRAVITY_MASTER_PROMPT.md`)
- **Alcance:** Gobernanza transversal del repositorio, auditoría completa y suite de habilidades para desarrollo futuro.

## 2. Solicitud en Lenguaje Natural
Ejecutar la auditoría completa basada en evidencia del proyecto `gestion-mensajeria`, crear el sistema duradero de gobernanza y reglas de espacio de trabajo (`AGENTS.md`), diseñar e implementar la suite de habilidades específicas del proyecto en `.agents/skills/`, documentar el catálogo de habilidades, el flujo de desarrollo guiado por especificaciones y establecer el sistema de especificaciones en `specs/`.

## 3. Comportamiento Actual y Evidencia
- El repositorio contenía el código funcional de una aplicación de escritorio Windows desarrollada con Python 3.14 y CustomTkinter.
- Existían cambios de trabajo activos sin confirmar en 10 archivos de código (`app.py`, `core/config.py`, `database/database.py`, `database/exportador.py`, `ui/modals.py` y pestañas en `ui/tabs/`).
- No existía un archivo de instrucciones de gobernanza (`AGENTS.md`), ni directorio `.agents/skills/`, ni documentación arquitectónica formal en `docs/`, ni estructura formal de especificaciones en `specs/`.

## 4. Comportamiento Deseado
- Contar con un archivo `docs/project-audit.md` con la auditoría real y exhaustiva de todas las dimensiones del software.
- Disponer de `AGENTS.md` y reglas en `.agents/rules/` que obliguen a cualquier sesión futura de Antigravity a seguir el protocolo Spec-First antes de tocar código.
- Disponer de una colección integral de 11 habilidades del proyecto en `.agents/skills/<skill-name>/SKILL.md` cubriendo arquitectura, UI, lógica de mensajería, clientes, SQLite, reportes Excel, finanzas, seguridad, empaquetado y control de calidad.
- Disponer de `docs/skills-catalog.md` y `docs/development-workflow.md`.
- Disponer de la estructura `specs/` con su índice `README.md` y plantilla `specs-template.md`.
- No alterar ni corromper los cambios locales de código preexistentes del usuario.

## 5. Metas y No-Metas
- **Metas:**
  - Auditar la arquitectura, base de datos, dependencias y reglas de negocio del software real.
  - Crear la infraestructura completa de gobernanza y habilidades sin límites arbitrarios.
  - Ejecutar y documentar las pruebas de línea base de compilación sintáctica y verificación de base de datos.
- **No-Metas:**
  - No modificar la lógica de negocio ni la apariencia de la aplicación de usuario en este paso.
  - No revertir ni sobrescribir los cambios pendientes en el árbol de trabajo de Git.

## 6. Áreas y Archivos Afectados
- `docs/project-audit.md`: Creado.
- `AGENTS.md`: Creado.
- `.agents/rules/spec-first.md`: Creado.
- `.agents/rules/code-standards.md`: Creado.
- `.agents/skills/spec-first-development/SKILL.md`: Creado.
- `.agents/skills/python-desktop-architecture/SKILL.md`: Creado.
- `.agents/skills/customtkinter-ui-design/SKILL.md`: Creado.
- `.agents/skills/mensajeria-domain-logic/SKILL.md`: Creado.
- `.agents/skills/clientes-grupos-management/SKILL.md`: Creado.
- `.agents/skills/sqlite-data-layer/SKILL.md`: Creado.
- `.agents/skills/excel-reports-export/SKILL.md`: Creado.
- `.agents/skills/finanzas-gastos-tracking/SKILL.md`: Creado.
- `.agents/skills/security-authentication/SKILL.md`: Creado.
- `.agents/skills/pyinstaller-packaging/SKILL.md`: Creado.
- `.agents/skills/desktop-testing-qa/SKILL.md`: Creado.
- `docs/skills-catalog.md`: Creado.
- `docs/development-workflow.md`: Creado.
- `specs/README.md`: Creado.
- `specs/templates/specs-template.md`: Creado.
- `specs/changes/2026-11-02-bootstrap-governance-audit/specs.md`: Creado.

## 7. Skills Relevantes Seleccionadas
- `spec-first-development`: Gobernanza del ciclo de especificación.
- `desktop-testing-qa`: Verificación de línea base con `py_compile` y `check_db.py`.

## 8. Plan de Implementación
1. Inspección inicial del código, estructura de carpetas, dependencias y estado de Git.
2. Elaboración del documento exhaustivo de auditoría `docs/project-audit.md`.
3. Redacción del archivo rector `AGENTS.md` y reglas persistentes en `.agents/rules/`.
4. Creación individual de las 11 habilidades especializadas con frontmatter YAML válido.
5. Elaboración de los índices de habilidades (`docs/skills-catalog.md`) y flujo (`docs/development-workflow.md`).
6. Creación del directorio de especificaciones, plantilla y especificación del bootstrap.
7. Ejecución de pruebas de línea base y verificación de integridad de archivos.

## 9. Criterios de Aceptación
- [x] El repositorio real ha sido inspeccionado y la auditoría registra evidencia comprobable y limitaciones.
- [x] Los cambios locales preexistentes en Git no fueron alterados.
- [x] Las instrucciones raíz `AGENTS.md` aplican el protocolo Spec-First de forma duradera.
- [x] Cada área relevante del proyecto cuenta con su propia habilidad en `.agents/skills/` con frontmatter YAML válido.
- [x] El catálogo de habilidades indexa todas las habilidades y explica sus disparadores.
- [x] La plantilla de especificación contiene las 19 secciones estandarizadas.
- [x] Las pruebas de línea base (compilación y conexión a SQLite) fueron ejecutadas con éxito real.

## 10. Plan de Pruebas y Verificación
- **Prueba 1:** Compilación estática de todos los archivos Python del proyecto con `py_compile`.
- **Prueba 2:** Ejecución de `check_db.py` para verificar conexión con SQLite y tablas.
- **Prueba 3:** Validación sintáctica de archivos `.md` y frontmatter YAML de skills.
- **Prueba 4:** `git status` para confirmar que los archivos preexistentes no fueron tocados.

## 11. Impacto en Diseño y Accesibilidad
- No aplica a código de producción; la documentación promueve el uso del token central `COLORS` y `CTkToolTip`.

## 12. Impacto en Datos, API y Compatibilidad
- No se realizaron modificaciones en la base de datos de producción; solo lectura de esquemas existentes.

## 13. Impacto en Seguridad, Privacidad y Permisos
- Se garantizó que ninguna contraseña real sea expuesta en los documentos de auditoría o skills.

## 14. Riesgos y Mitigaciones
- **Riesgo:** Sobrescribir cambios de código no confirmados del usuario.
- **Mitigación:** Ningún archivo `.py` de la aplicación fue editado en este paso de bootstrap.

## 15. Dependencias y Suposiciones
- Python 3.14.0 en Windows.
- Dependencias de CustomTkinter, openpyxl, tkcalendar operativas en el entorno.

## 16. Estrategia de Rollback / Reversión
- En caso de requerirse revertir los archivos de gobernanza, basta con eliminar las carpetas `docs/`, `specs/`, `.agents/` y el archivo `AGENTS.md`.

---

## 17. Resultados de la Implementación
- Se crearon 19 archivos nuevos correspondientes a gobernanza, auditoría, reglas, habilidades y plantillas.
- Ningún archivo de código existente fue editado o eliminado.
- Cero desviaciones del plan de arranque estipulado en el prompt maestro.

## 18. Resultados de la Validación
| Verificación / Prueba | Comando o Método | Resultado | Notas y Evidencia |
| :--- | :--- | :--- | :--- |
| Versión de Runtime | `python --version` | `PASS` | Python 3.14.0 |
| Compilación de Sintaxis | `python -m py_compile app.py core/config.py database/database.py database/exportador.py ui/modals.py ui/tabs/*.py` | `PASS` | 0 errores de sintaxis en los 10 archivos fuente |
| Conexión e Inspección SQLite | `python check_db.py` | `PASS` | Tablas y columnas leídas exitosamente desde `%APPDATA%\MensajeriaApp\mensajeria.db` |
| Verificación de Árbol Git | `git status` | `PASS` | Árbol limpio de modificaciones no deseadas; cambios de usuario preservados intactos |

## 19. Estado Final y Pendientes
- **Estado Final:** `VERIFIED`
- **Observaciones finales:** La infraestructura de gobernanza y las 11 habilidades quedan completamente instaladas y listas para gobernar cualquier tarea futura solicitada por el usuario.
