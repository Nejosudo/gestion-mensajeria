---
name: desktop-testing-qa
description: Estrategias de aseguramiento de calidad y pruebas para la aplicación de escritorio, incluyendo verificación de sintaxis, pruebas headless de lógica de negocio y checklist de regresión visual.
---

# Skill: Aseguramiento de Calidad y Pruebas (Desktop Testing & QA)

## 1. Propósito y Alcance
Esta habilidad establece el marco de control de calidad para el proyecto `gestion-mensajeria`. Dado que se trata de una aplicación GUI para Windows sin una suite preexistente de pruebas automatizadas, define cómo verificar de forma segura y fiable los cambios en código, lógica de base de datos y comportamiento visual antes de dar por completada una tarea.

## 2. Cuándo Usar Esta Skill
- En el paso 5 del flujo obligatorio de desarrollo (`AGENTS.md`) tras implementar cualquier cambio.
- Al verificar la integridad sintáctica de todos los módulos Python del proyecto.
- Al comprobar cálculos matemáticos y transacciones de base de datos sin necesidad de levantar manualmente la ventana gráfica completa (pruebas headless).
- Al preparar el informe de verificación con estados `PASS`, `FAIL`, `BLOCKED` o `NOT RUN`.

## 3. Niveles de Verificación

### Nivel 1: Compilación de Sintaxis y Análisis Estático
Comprobar que no existan errores de sintaxis, sangría o importaciones rotas:
```powershell
python -m py_compile app.py core/config.py database/database.py database/exportador.py ui/modals.py ui/tabs/*.py
```
*Criterio:* Debe retornar código de salida `0` sin imprimir trazas de error.

### Nivel 2: Verificación de Base de Datos y Consultas (Headless)
Ejecutar scripts rápidos de verificación sin GUI para validar que las funciones de base de datos responden adecuadamente:
```powershell
python check_db.py
```
O pruebas de cálculo financiero en un entorno de pruebas aislado (por ejemplo, validar que `db.get_porcentaje_empresa()` retorne un flotante válido).

### Nivel 3: Pruebas de Regresión Visual e Interacción (Manual / Interactivo)
Al alterar componentes de interfaz:
- [ ] Verificar que la ventana principal abra y se redimensione adecuadamente.
- [ ] Comprobar que los tooltips se muestren y se destruyan al mover el cursor fuera del widget.
- [ ] Validar que los diálogos modales aparezcan centrados y tomen el foco con `focus_force()`.
- [ ] Confirmar que los cambios en una pestaña se reflejen en las demás tras cambiar de pestaña (`_on_tab_switch`).

## 4. Regla Estricta contra Falsas Afirmaciones
- **Nunca reportar `PASS`** si la prueba no fue efectivamente ejecutada en la consola o verificada en pantalla.
- Si una prueba no puede ejecutarse porque requiere interacción manual o un dispositivo no disponible en la sesión de agente, registrar explícitamente `BLOCKED` o `NOT RUN` junto con la razón detallada.

## 5. Criterios de Aceptación y Definición de Hecho (DoD)
- [ ] Todos los archivos `.py` modificados compilan limpiamente con `py_compile`.
- [ ] Las consultas SQLite asociadas al cambio no producen bloqueos de base de datos.
- [ ] Se revisa el diff de Git (`git diff`) para descartar cambios accidentales en archivos no relacionados.
- [ ] La tabla de verificación en `specs.md` refleja fielmente los resultados obtenidos.
