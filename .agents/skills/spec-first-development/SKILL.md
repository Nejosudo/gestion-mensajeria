---
name: spec-first-development
description: Guía obligatoria para gestionar cualquier cambio o tarea en el proyecto mediante el protocolo de especificación previa (specs.md), asegurando trazabilidad, control de alcance y validaciones reales antes de modificar código.
---

# Skill: Desarrollo Guiado por Especificaciones (Spec-First Development)

## 1. Propósito y Alcance
Esta habilidad rige el proceso formal y obligatorio que debe seguirse para **cualquier solicitud de modificación** en el proyecto `gestion-mensajeria`. Establece que ninguna línea de código fuente debe editarse antes de que exista en el disco un documento de especificación técnica (`specs.md`) debidamente estructurado y validado.

## 2. Cuándo Usar Esta Skill
- Se debe activar **al inicio de cualquier requerimiento del usuario**, sin excepción alguna.
- Aplica a tareas grandes (nueva funcionalidad, cambio de base de datos) y a tareas diminutas (cambio de color de botón, ajuste de un texto, validación de campo).

## 3. Cuándo No Usar / Límites
- No sustituye las habilidades técnicas de implementación (por ejemplo, para diseñar la interfaz use `customtkinter-ui-design`, o para consultas SQLite use `sqlite-data-layer`).
- Debe coordinarse primero con esta skill y luego invocar las habilidades específicas del dominio afectado.

## 4. Archivos y Contexto a Inspeccionar
- `specs/README.md` (Índice de especificaciones)
- `specs/templates/specs-template.md` (Plantilla oficial de especificación)
- `specs/changes/` (Historial de especificaciones previas)
- Archivos fuente relevantes al requerimiento antes de redactar la especificación.

## 5. Procedimiento Paso a Paso
1. **Comprensión y Delimitación:**
   - Leer la solicitud del usuario y verificar los archivos reales afectados.
   - Definir qué está dentro del alcance (**Metas**) y qué queda estrictamente fuera (**No-metas**).
2. **Generación del Archivo de Especificación:**
   - Crear una carpeta con la fecha actual y un slug descriptivo:  
     `specs/changes/YYYY-MM-DD-<slug>/specs.md`.
   - Copiar la estructura de `specs/templates/specs-template.md`.
3. **Completado de Secciones Requeridas:**
   - Metadatos del requerimiento y estado inicial (`DRAFT` o `READY`).
   - Evidencia del comportamiento actual citando rutas absolutas o relativas reales.
   - Comportamiento deseado con criterios de aceptación cuantificables (checkboxes `[ ]`).
   - Selección explícita de las skills del proyecto que gobernarán la implementación.
   - Plan de implementación ordenado y estrategia de reversión/rollback.
4. **Puerta de Calidad (Quality Gate):**
   - Asegurarse de que no queden suposiciones no verificadas o riesgos no mitigados.
5. **Implementación y Verificación:**
   - Ejecutar los cambios en código fuente guiados únicamente por la especificación.
   - Ejecutar las pruebas reales (`PASS`/`FAIL`) y registrarlas en `specs.md`.
6. **Cierre:**
   - Cambiar el estado de `specs.md` a `VERIFIED` o `PARTIALLY VERIFIED`.
   - Registrar la entrada en el archivo `specs/README.md`.

## 6. Convenciones del Proyecto
- Formato de fecha estándar: `YYYY-MM-DD`.
- Nombres de carpeta en minúsculas separados por guiones: `specs/changes/2026-11-02-ajustar-color-boton/specs.md`.
- No alterar especificaciones de tareas anteriores a menos que sea una iteración directa sobre la misma tarea.

## 7. Criterios de Aceptación y DoD
- [ ] El archivo `specs.md` existe en disco antes de la primera edición en `.py`.
- [ ] Los criterios de aceptación son verificables de manera objetiva.
- [ ] La tabla de verificación contiene resultados basados en comandos ejecutados en la sesión.
- [ ] El estado final de la especificación se actualiza al terminar el trabajo.

## 8. Modos de Falla Comunes
- *Modificar el código primero y redactar la especificación después:* Violación directa del protocolo.
- *Criterios vagos como "funciona bien":* Se deben usar afirmaciones comprobables como "el botón lanza el diálogo X y la consulta Y retorna Z".
- *Declarar pruebas aprobadas sin ejecutarlas:* Nunca asuma que el código compila o funciona sin ejecutar los comandos correspondientes.
