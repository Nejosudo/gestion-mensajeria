# Directorio de Especificaciones Técnicas (Specs)

Este directorio aloja todas las especificaciones formales de cambios solicitados para el proyecto `gestion-mensajeria`, siguiendo el protocolo obligatorio **Spec-First Development**.

---

## 1. Convención de Nomenclatura

Cada solicitud de cambio debe ubicarse en su propia subcarpeta dentro de `specs/changes/` bajo el siguiente formato:

```text
specs/changes/YYYY-MM-DD-<slug-descriptivo>/specs.md
```

- `YYYY-MM-DD`: Fecha en que se recibe y especifica la tarea (ejemplo: `2026-11-02`).
- `<slug-descriptivo>`: Resumen conciso en minúsculas separado por guiones (ejemplo: `cambiar-color-boton-nuevo`).
- `specs.md`: Archivo Markdown estructurado siguiendo la plantilla `specs/templates/specs-template.md`.

---

## 2. Plantilla Reutilizable

Antes de modificar cualquier archivo de implementación (.py, .spec, etc.), copie la plantilla ubicada en:
- [`specs/templates/specs-template.md`](file:///specs/templates/specs-template.md)

Llene rigurosamente las 19 secciones requeridas. Las secciones 1 a 16 se redactan **antes de escribir código**; las secciones 17 a 19 se completan **después de implementar y probar**.

---

## 3. Registro Histórico de Especificaciones

| Fecha | Slug / Tarea | Archivo de Especificación | Estado | Descripción Breve |
| :--- | :--- | :--- | :--- | :--- |
| `2026-11-02` | `bootstrap-governance-audit` | `specs/changes/2026-11-02-bootstrap-governance-audit/specs.md` | `VERIFIED` | Habilitación inicial del sistema de gobernanza, auditoría del repositorio y suite de skills. |
| `2026-11-09` | `cambiar-color-login-rojo` | `specs/changes/2026-11-09-cambiar-color-login-rojo/specs.md` | `VERIFIED` | Cambio del esquema cromático del login de azul a rojo en botón, bordes y cabecera. |
| `2026-11-17` | `tab-clientes-color-naranja-recuadros` | `specs/changes/2026-11-17-tab-clientes-color-naranja-recuadros/specs.md` | `IN PROGRESS` | Pestaña de clientes con temática naranja y vista optimizada de clientes con recuadros interactivos. |
| `2026-11-20` | `convertir-app-web-responsiva` | `specs/changes/2026-11-20-convertir-app-web-responsiva/specs.md` | `PARTIALLY VERIFIED` | Versión web responsiva con FastAPI + HTML/CSS/JS en paralelo a la app de escritorio, compartiendo SQLite y exportación Excel. |
| `2026-11-20` | `mejora-ui-web-responsiva` | `specs/changes/2026-11-20-mejora-ui-web-responsiva/specs.md` | `PARTIALLY VERIFIED` | Mejora visual y adaptación web-nativa (modales de confirmación, tablas tipo tarjeta en móvil, chips rápidos y resumen en Facturas). |
| `2026-11-20` | `adaptar-ui-mobile-flet-a-web` | `specs/changes/2026-11-20-adaptar-ui-mobile-flet-a-web/specs.md` | `PARTIALLY VERIFIED` | Adaptación de la UI móvil Flet (`COLORS_LIGHT`/`COLORS_DARK`, login circular azul, avatares y desglose de ingresos) a web responsiva para PC. |
| `2026-11-20` | `migracion-postgres-despliegue-vercel` | `specs/changes/2026-11-20-migracion-postgres-despliegue-vercel/specs.md` | `PARTIALLY VERIFIED` | Capa dual PostgreSQL/SQLite, entrypoint `api/index.py` y `vercel.json` listos; despliegue final bloqueado por falta de sesión Vercel CLI y `DATABASE_URL`. |
| `2026-11-20` | `configurar-neon-postgres` | `specs/changes/2026-11-20-configurar-neon-postgres/specs.md` | `VERIFIED` | Proyecto Neon `silent-moon-53983929` inicializado y verificado end-to-end con `.env.local` y 9 tablas en PostgreSQL. |
| `2026-11-28` | `formato-militar-fechas-horas` | `specs/changes/2026-11-28-formato-militar-fechas-horas/specs.md` | `VERIFIED` | Manejo de horas/fechas con zona horaria Colombia (UTC-5), formato militar 24h `YYYY-MM-DD HH:mm` y sincronización de filtros de fecha en Facturas y Liquidaciones. |

---

## 4. Reglas de Mantenimiento
- Nunca sobrescribir una especificación de una tarea distinta.
- Si una tarea requiere revisiones o seguimiento inmediato, registre una subsección de historial de revisiones con fecha dentro del mismo archivo `specs.md`.
- Al finalizar una tarea y verificarla, actualice esta tabla con el enlace correspondiente y el estado final.
