---
name: pyinstaller-packaging
description: Empaquetado y distribución de la aplicación de escritorio como ejecutable independiente para Windows (.exe) mediante PyInstaller y app.spec, gestionando assets, íconos e imports ocultos.
---

# Skill: Empaquetado y Distribución con PyInstaller

## 1. Propósito y Alcance
Esta habilidad guía la configuración y generación del archivo ejecutable binario para Windows (`dist/GestionMensajeria.exe`) a partir del código fuente de Python. Establece el procedimiento para incluir bibliotecas de terceros con assets nativos (CustomTkinter, CTkMessagebox) e íconos de la aplicación sin generar fallos en tiempo de ejecución.

## 2. Cuándo Usar Esta Skill
- Al preparar una nueva versión o release para entregar al cliente.
- Al añadir nuevas dependencias de terceros que incluyan archivos no-Python (assets, JSON, fuentes, íconos).
- Al solucionar fallos de inicio del `.exe` generado (pantallas negras, excepciones de importación o errores `FileNotFoundError` al buscar assets).

## 3. Configuración de `app.spec`
El archivo `app.spec` es la fuente única de verdad para la compilación con PyInstaller. Puntos clave:
1. **Recolección de Assets de CustomTkinter y CTkMessagebox:**
   ```python
   import customtkinter, CTkMessagebox
   ctk_dir = os.path.dirname(customtkinter.__file__)
   mb_dir = os.path.dirname(CTkMessagebox.__file__)
   datas = [
       (os.path.join(ctk_dir, 'assets'), 'customtkinter/assets'),
       (os.path.join(mb_dir, 'icons'), 'CTkMessagebox/icons'),
       ('imagenes', 'imagenes'),
   ]
   ```
2. **Imports Ocultos (`hiddenimports`):**
   - Asegurarse de declarar: `['customtkinter', 'CTkMessagebox', 'database', 'openpyxl', 'tkcalendar', 'babel.numbers']`.
   - `babel.numbers` es indispensable porque `tkcalendar` lo requiere internamente para localización de fechas en español.
3. **Modo Ventana vs Consola:**
   - Para producción: `console=False` (evita que aparezca la ventana negra de símbolo del sistema).
   - Para depuración de cierres inesperados: cambiar temporalmente a `console=True`.

## 4. Procedimiento de Compilación
Para generar el ejecutable desde la raíz del proyecto:
```powershell
pyinstaller --clean app.spec
```
El archivo resultante se ubicará en `dist/GestionMensajeria.exe`.

## 5. Criterios de Aceptación y Validación
- El ejecutable generado debe iniciar y abrir la ventana de login sin arrojar diálogos de error de PyInstaller.
- Verificar que el tamaño de `dist/GestionMensajeria.exe` sea coherente (aproximadamente 30MB a 35MB).
- Asegurarse de que el directorio `dist/` y `build/` permanezcan ignorados por Git de acuerdo con `.gitignore`.
