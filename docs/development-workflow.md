# Flujo de Desarrollo del Proyecto — Ciclo de Vida de Tareas (Development Workflow)

Este documento detalla el ciclo de vida estándar y obligatorio para cualquier modificación en el proyecto `gestion-mensajeria`.

---

## 1. Principio Fundamental: Especificar Primero, Implementar Después

En este repositorio está **prohibido modificar archivos de código (.py), configuración o esquemas de base de datos** sin haber creado previamente un archivo de especificación técnica `specs.md` en disco.

Incluso ante solicitudes consideradas mínimas o triviales (ej. *"cambiar el color del botón Nuevo Mensajero a azul"* o *"renombrar la columna Base"*), el procedimiento debe cumplirse en su totalidad.

---

## 2. Fases del Flujo de Trabajo

```mermaid
flowchart TD
    A["Fase 1: Recepción y Comprensión del Requerimiento"] --> B["Fase 2: Inspección del Código Existente"]
    B --> C["Fase 3: Selección de Skills Aplicables"]
    C --> D["Fase 4: Redacción del archivo specs.md"]
    D --> E["Fase 5: Quality Gate de la Especificación"]
    E --> F["Fase 6: Implementación Acotada en Código"]
    F --> G["Fase 7: Verificación Real y Pruebas"]
    G --> H["Fase 8: Actualización de specs.md con Resultados"]
    H --> I["Fase 9: Entrega del Informe Final en Español"]
```

### Fase 1: Recepción y Comprensión del Requerimiento
- Analizar la solicitud del usuario o evaluador.
- Identificar el objetivo exacto sin asumir requisitos no pedidos ni sobrediseñar.

### Fase 2: Inspección del Código Existente
- Localizar los archivos y líneas relevantes en el repositorio.
- Verificar el estado actual de Git (`git status`) para no alterar cambios previos del usuario.
- Determinar cómo se implementa actualmente el comportamiento a modificar.

### Fase 3: Selección de Skills Aplicables
- Consultar `docs/skills-catalog.md` y leer el archivo `SKILL.md` de cada habilidad pertinente en `.agents/skills/`.
- Seleccionar siempre `spec-first-development` junto a las habilidades técnicas del dominio involucrado.

### Fase 4: Redacción del archivo `specs.md`
- Crear una nueva carpeta en `specs/changes/YYYY-MM-DD-<slug>/`.
- Tomar como base `specs/templates/specs-template.md`.
- Llenar rigurosamente todas las 19 secciones estándar.
- Establecer criterios de aceptación concretos con casillas de verificación `[ ]`.

### Fase 5: Quality Gate de la Especificación
- Validar que la especificación contenga:
  - Metas y no-metas claras.
  - Comportamiento actual evidenciado con rutas reales.
  - Criterios de aceptación comprobables y verificables objetivamente.
  - Plan de rollback definido.

### Fase 6: Implementación Acotada en Código
- Modificar única y exclusivamente los archivos planificados en la especificación.
- Mantener las convenciones de estilo de `core/config.py` y `AGENTS.md`.
- No alterar código no relacionado.

### Fase 7: Verificación Real y Pruebas
- Ejecutar verificación de sintaxis con `python -m py_compile`.
- Ejecutar scripts de comprobación headless (por ejemplo, `check_db.py` o scripts auxiliares en caso de lógica de base de datos).
- Comprobar visualmente los componentes de UI si el entorno lo permite, o reportar honestamente `NOT RUN` / `BLOCKED` con la limitación explícita.
- **Regla estricta:** No registrar `PASS` sin haber corrido el comando y verificado la salida.

### Fase 8: Actualización de `specs.md`
- Llenar las secciones 17 (*Resultados de la Implementación*), 18 (*Resultados de la Validación*) y 19 (*Estado Final*) en el archivo `specs.md`.
- Cambiar el estado del documento a `VERIFIED` o `PARTIALLY VERIFIED`.
- Registrar la nueva entrada en la tabla de `specs/README.md`.

### Fase 9: Entrega del Informe Final en Español
- Redactar la respuesta al usuario siguiendo el formato obligatorio estipulado en `AGENTS.md` y la Sección 10 del prompt maestro:
  1. Resumen
  2. Especificación
  3. Skills utilizadas
  4. Archivos creados
  5. Archivos editados
  6. Archivos eliminados
  7. Pruebas y verificaciones (Tabla con `Check`, `Resultado`, `Evidencia / Notas`)
  8. Riesgos, limitaciones y pendientes
  9. Estado final
