# Especificación Técnica — [Título de la Tarea]

## 1. Título y Metadatos
- **ID / Slug:** `YYYY-MM-DD-<slug-descriptivo>`
- **Fecha:** `YYYY-MM-DD`
- **Estado:** `DRAFT` | `READY` | `IN PROGRESS` | `IMPLEMENTED` | `VERIFIED` | `PARTIALLY VERIFIED` | `BLOCKED`
- **Solicitante / Disparador:** [Usuario / Evaluador / Requerimiento interno]
- **Alcance:** [Puntual / Modular / Transversal]

## 2. Solicitud en Lenguaje Natural
[Descripción textual exacta del cambio solicitado sin expandir arbitrariamente el requerimiento]

## 3. Comportamiento Actual y Evidencia
[Describir cómo se comporta actualmente el sistema, citando rutas reales de archivos, componentes, funciones o tablas de base de datos]
- **Archivos / Líneas de evidencia:** `ruta/al/archivo.py#LXX`
- **Comportamiento observado:** ...

## 4. Comportamiento Deseado
[Definir con precisión qué debe cambiar exactamente y qué debe permanecer inalterado]

## 5. Metas y No-Metas
- **Metas (In Scope):**
  - ...
- **No-Metas (Out of Scope):**
  - No refactorizar módulos no relacionados.
  - ...

## 6. Áreas y Archivos Afectados
- `ruta/al/archivo_a_modificar.py`: [Explicación del cambio esperado]

## 7. Skills Relevantes Seleccionadas
- `spec-first-development`: [Razón de uso]
- `[nombre-de-otra-skill]`: [Razón de uso]

## 8. Plan de Implementación
1. [Paso 1...]
2. [Paso 2...]
3. [Paso 3...]

## 9. Criterios de Aceptación
- [ ] [Criterio 1: Observable y comprobable]
- [ ] [Criterio 2: ...]

## 10. Plan de Pruebas y Verificación
- **Pruebas de compilación / estáticas:** `python -m py_compile ...`
- **Pruebas de lógica / datos:** [Comandos o scripts headless]
- **Pruebas visuales / interacción:** [Pasos de comprobación manual o estados observados]
- **Casos de regresión a vigilar:** ...

## 11. Impacto en Diseño y Accesibilidad
- **Tokens de color:** [Tokens de `COLORS` a utilizar o `No aplica`]
- **Componentes y estados:** [Hover, focus, disabled, modales]
- **Responsividad:** [Comportamiento en redimensión de ventana]

## 12. Impacto en Datos, API y Compatibilidad
- **Esquema de Base de Datos:** [Nuevas columnas con migración idempotente o `No aplica`]
- **Integridad referencial:** [Claves foráneas y consistencia de datos]
- **Compatibilidad con versiones previas:** ...

## 13. Impacto en Seguridad, Privacidad y Permisos
- **Contraseñas / Autorización:** [¿Requiere contraseña login, operativa o de tab?]
- **Protección de datos:** [Confirmar que no se expondrán contraseñas ni datos sensibles]

## 14. Riesgos y Mitigaciones
- **Riesgo:** ...
- **Mitigación:** ...

## 15. Dependencias y Suposiciones
- **Dependencias verificadas:** Python 3.14, CustomTkinter, SQLite.
- **Suposiciones explícitas:** ...

## 16. Estrategia de Rollback / Reversión
[Instrucciones exactas para revertir el cambio de forma limpia y segura si algo falla]

---

*(Las siguientes secciones se completan después de la implementación y las pruebas)*

## 17. Resultados de la Implementación
- **Archivos editados:** `ruta/al/archivo.py`
- **Archivos creados:** `ruta/al/archivo.py`
- **Desviaciones del plan original:** [Ninguna / Detalle de ajustes]

## 18. Resultados de la Validación
| Verificación / Prueba | Comando o Método | Resultado (`PASS`/`FAIL`/`BLOCKED`/`NOT RUN`) | Notas y Evidencia |
| :--- | :--- | :--- | :--- |
| Compilación de sintaxis | `python -m py_compile ...` | `PASS` | ... |
| Prueba de lógica | ... | `PASS` | ... |

## 19. Estado Final y Pendientes
- **Estado Final:** `VERIFIED` | `PARTIALLY VERIFIED` | `BLOCKED`
- **Observaciones finales:** ...
