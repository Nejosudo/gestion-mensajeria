---
description: Regla de cumplimiento estricto para desarrollo guiado por especificaciones (Spec-First)
---

# Regla: Desarrollo Guiado por Especificaciones (Spec-First)

1. Antes de realizar cualquier cambio en código fuente (.py), configuración o base de datos:
   - Debe crearse el archivo `specs/changes/YYYY-MM-DD-<slug>/specs.md`.
   - La especificación debe contener: estado, solicitud original, comportamiento actual con rutas concretas, comportamiento deseado, metas y no-metas, archivos afectados, skills aplicadas, plan de implementación y criterios de aceptación verificables.
2. Está terminantemente prohibido editar código antes de que el archivo de especificación exista en el disco.
3. No se permiten suposiciones ni verificaciones inventadas: todo check reportado debe haber sido ejecutado efectivamente.
4. Tras implementar, se debe actualizar la sección de resultados en la especificación antes de responder al usuario.
