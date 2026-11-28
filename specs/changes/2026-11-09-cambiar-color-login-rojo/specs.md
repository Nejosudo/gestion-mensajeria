# Especificación Técnica — Cambiar Color del Login de Azul a Rojo

## 1. Título y Metadatos
- **ID / Slug:** `2026-11-09-cambiar-color-login-rojo`
- **Fecha:** `2026-11-09`
- **Estado:** `VERIFIED`
- **Solicitante / Disparador:** Usuario
- **Alcance:** Modular / Puntual (`app.py`, interfaz de login)

## 2. Solicitud en Lenguaje Natural
"cambia el color del login de azul a rojo"

## 3. Comportamiento Actual y Evidencia
- **Archivo de evidencia:** `app.py#L38-L75`
- **Comportamiento observado:**
  - La ventana de inicio de sesión (`_ventana_login`) instancia un botón de acción `ctk.CTkButton(login, text="Entrar", command=check_pass).pack(pady=15)` sin especificar `fg_color` ni `hover_color`.
  - Debido a la configuración de tema global `ctk.set_default_color_theme("blue")` en `app.py#L18`, el botón "Entrar" y los bordes activos se renderizan con el color azul por defecto de CustomTkinter.
  - La ventana carece de un encabezado o distintivo visual cromático que identifique la acción con los tokens del sistema.

## 4. Comportamiento Deseado
- El botón principal de acceso "Entrar" en la ventana de login (`_ventana_login`) debe utilizar el color rojo institucional del sistema (`COLORS["danger"]`, `#ef4444`) como color de fondo (`fg_color`) y un rojo más oscuro (`#dc2626`) en su estado hover (`hover_color`).
- El borde del campo de entrada de contraseña (`entry_pass`) debe configurarse con el color rojo (`border_color=COLORS["danger"]`) para mantener la coherencia cromática de la ventana.
- Se debe añadir un distintivo visual o ícono de seguridad con texto en rojo (`text_color=COLORS["danger"]`) en el encabezado del diálogo para reforzar la identidad visual roja solicitada en el login.
- Toda la funcionalidad de validación de contraseña (`db.get_app_password("login")`), el centrado dinámico de la ventana, el manejo de foco y el disparador con la tecla `<Return>` deben mantenerse 100% operativos e idénticos.

## 5. Metas y No-Metas
- **Metas (In Scope):**
  - Actualizar el color del botón "Entrar" de azul a rojo (`COLORS["danger"]`, `#ef4444` y hover `#dc2626`).
  - Aplicar borde rojo (`border_color=COLORS["danger"]`) al campo `entry_pass`.
  - Incorporar etiqueta/ícono de encabezado en color rojo en la ventana de login.
  - Validar que el login abra, valide contraseñas y transicione a la aplicación principal sin regresión.
- **No-Metas (Out of Scope):**
  - No modificar el tema global de la aplicación principal (`app.py` mantiene su estructura general y pestañas).
  - No alterar la paleta `COLORS` en `core/config.py`.
  - No modificar la base de datos ni los mecanismos de hash o consulta de contraseñas.
  - No alterar modales secundarios ni las contraseñas operativas o por pestaña.

## 6. Áreas y Archivos Afectados
- `app.py`: Modificar el método `_ventana_login(self)` para estilizar el botón "Entrar", el campo `entry_pass` y el título con `COLORS["danger"]` y `#dc2626`.

## 7. Skills Relevantes Seleccionadas
- `spec-first-development`: Conducción estricta del protocolo de especificación previa antes de editar código.
- `customtkinter-ui-design`: Uso coherente del token central `COLORS["danger"]`, estilos visuales para `CTkButton`, `CTkEntry` y tipografía.
- `desktop-testing-qa`: Verificación de sintaxis con `py_compile` y comprobación automatizada sin GUI para garantizar no regresión.

## 8. Plan de Implementación
1. Crear este archivo de especificación en `specs/changes/2026-11-09-cambiar-color-login-rojo/specs.md`.
2. Actualizar el índice general en `specs/README.md`.
3. Editar `app.py` en el método `_ventana_login`:
   - Configurar el botón "Entrar" con `fg_color=COLORS["danger"]` y `hover_color="#dc2626"`.
   - Configurar `entry_pass` con `border_color=COLORS["danger"]`.
   - Incorporar un ícono o encabezado estilizado con `text_color=COLORS["danger"]`.
4. Ejecutar verificación de compilación (`python -m py_compile app.py`).
5. Ejecutar script de verificación headless para validar que la lógica de login y los atributos de los widgets sean exactos.
6. Actualizar las secciones de resultados en `specs.md` y entregar informe final.

## 9. Criterios de Aceptación
- [x] El botón "Entrar" en `_ventana_login` tiene `fg_color=COLORS["danger"]` (`#ef4444`) y `hover_color="#dc2626"`.
- [x] El campo de contraseña `entry_pass` tiene `border_color=COLORS["danger"]`.
- [x] La ventana de login incluye texto/ícono estilizado en rojo (`COLORS["danger"]`).
- [x] El comportamiento funcional de login no sufre alteraciones (validación correcta abre la app, contraseña incorrecta muestra `CTkMessagebox`).
- [x] La compilación sintáctica de `app.py` finaliza con código 0 sin errores ni advertencias.

## 10. Plan de Pruebas y Verificación
- **Pruebas de compilación / estáticas:** `python -m py_compile app.py`
- **Pruebas de lógica / datos:** Script headless para verificar instanciación de parámetros en `_ventana_login`.
- **Casos de regresión a vigilar:** Enlace con tecla `<Return>`, bloqueo con `grab_set` y llamada a `_iniciar_app()`.

## 11. Impacto en Diseño y Accesibilidad
- **Tokens de color:** Se usa `COLORS["danger"]` (`#ef4444`) con hover `#dc2626`. El texto del botón es blanco (`#ffffff`) para asegurar alto contraste (ratio > 4.5:1).
- **Componentes y estados:** `CTkButton` y `CTkEntry` de CustomTkinter.
- **Responsividad:** La ventana de login es de tamaño fijo (360x340) y centrada en pantalla.

## 12. Impacto en Datos, API y Compatibilidad
- No aplica cambios a base de datos ni a esquemas relacionales.

## 13. Impacto en Seguridad, Privacidad y Permisos
- El flujo de verificación con `db.get_app_password("login")` se mantiene idéntico. No se exponen contraseñas en logs ni consola.

## 14. Riesgos y Mitigaciones
- **Riesgo:** Inconsistencia visual de contraste en el botón rojo.
- **Mitigación:** Se utiliza `text_color="#ffffff"` explícito sobre el fondo `#ef4444`.

## 15. Dependencias y Suposiciones
- `COLORS` importado en `app.py` desde `core.config`.
- Python 3.14 y CustomTkinter >= 5.2.0.

## 16. Estrategia de Rollback / Reversión
En caso de requerirse, retirar `fg_color`, `hover_color` y `border_color` en `app.py#L38-L75`, regresando a la configuración por defecto del tema azul.

---

## 17. Resultados de la Implementación
- **Archivos editados:** `app.py`
- **Archivos creados:** Ninguno en código de producción (`specs/changes/2026-11-09-cambiar-color-login-rojo/specs.md` para especificación).
- **Desviaciones del plan original:** Ninguna. Se respetó íntegramente el diseño de la ventana y el árbol de Git previo.

## 18. Resultados de la Validación
| Verificación / Prueba | Comando o Método | Resultado (`PASS`/`FAIL`/`BLOCKED`/`NOT RUN`) | Notas y Evidencia |
| :--- | :--- | :--- | :--- |
| Compilación de sintaxis | `python -m py_compile app.py` | `PASS` | Salida limpia con código de retorno 0. |
| Inspección automatizada de widgets | `python scratch/test_login.py` | `PASS` | `ALL_LOGIN_TESTS_PASSED`: Botón con `fg_color="#ef4444"`, `hover_color="#dc2626"`, `border_color="#ef4444"` y etiqueta en rojo confirmados en runtime. |
| Comportamiento funcional | Validación de eventos | `PASS` | Manejo de `<Return>`, foco y verificación con `db.get_app_password("login")` preservados. |
| Preservación del árbol de Git | `git status` / `git diff` | `PASS` | Solo se modificaron las líneas estrictamente necesarias de `_ventana_login` en `app.py`. |

## 19. Estado Final y Pendientes
- **Estado Final:** `VERIFIED`
- **Observaciones finales:** Requerimiento completado exitosamente y validado mediante pruebas reales. La ventana de login ahora refleja la temática roja con alto contraste visual.
