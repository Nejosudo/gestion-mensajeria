---
name: customtkinter-ui-design
description: Estándares de interfaz de usuario y diseño visual para CustomTkinter, incluyendo paleta central de colores, estilos ttk, fuentes, tooltips, modales y accesibilidad visual.
---

# Skill: Diseño de UI y Estilo Visual con CustomTkinter

## 1. Propósito y Alcance
Esta habilidad estandariza los aspectos visuales, componentes de interfaz y experiencia de usuario (UX) en el proyecto `gestion-mensajeria`. Garantiza la coherencia en paleta cromática, tipografías, estados de interacción (hover, focus, disabled) y comportamiento de widgets de CustomTkinter y Tkinter estándar.

## 2. Cuándo Usar Esta Skill
- Al añadir, estilizar o modificar botones, tarjetas, etiquetas, campos de texto, tablas o modales.
- Al implementar solicitudes de cambio de color, diseño de componentes, tamaños o disposición espacial (layout).
- Al agregar tooltips o enriquecer la experiencia visual del operador.

## 3. Tokens de Diseño y Paleta Central (`core/config.py`)
Todo color debe obtenerse exclusivamente del diccionario `COLORS`:
```python
COLORS = {
    "bg_dark":      "#f3f4f6",     # Fondo gris claro general
    "bg_card":      "#ffffff",     # Fondo blanco para tarjetas y contenedores
    "bg_input":     "#f9fafb",     # Fondo muy suave para inputs
    "accent":       "#3b82f6",     # Azul principal institucional
    "accent_hover": "#2563eb",     # Azul oscuro para estados hover
    "success":      "#10b981",     # Verde esmeralda para acciones positivas / ganancias
    "danger":       "#ef4444",     # Rojo para pagos, eliminaciones y alertas
    "warning":      "#f59e0b",     # Ámbar para advertencias
    "text":         "#1f2937",     # Texto principal gris oscuro
    "text_muted":   "#6b7280",     # Texto secundario y etiquetas atenuadas
    "border":       "#e5e7eb",     # Bordes sutiles
    "table_header": "#3b82f6",     # Encabezados de tablas
    "table_row_1":  "#ffffff",     # Filas impares
    "table_row_2":  "#f9fafb",     # Filas pares alternadas
    "highlight":    "#eff6ff",     # Azul claro de selección
}
```

## 4. Tipografía y Fuentes
- Fuentes estándar soportadas en Windows: `Arial` o `Segoe UI`.
- Tamaños estándar:
  - Títulos principales de módulo: `size=18` a `size=20`, `weight="bold"`.
  - Subtítulos de sección: `size=14` a `size=16`, `weight="bold"`.
  - Texto de cuerpo / campos / tablas: `size=11` a `size=13`.
  - Etiquetas auxiliares y fechas: `size=9` a `size=11`, color `COLORS["text_muted"]`.

## 5. Componente de Tooltip (`CTkToolTip`)
Para botones con íconos o controles compactos, se utiliza la clase `CTkToolTip` de `core/config.py`:
```python
from core.config import CTkToolTip
btn = ctk.CTkButton(parent, text="⚙️", ...)
CTkToolTip(btn, "Abrir configuración del sistema")
```
Esta clase incluye prevención de ventanas huérfanas mediante eventos `<Enter>`, `<Leave>`, `<ButtonPress>`, `<FocusOut>` y `<Unmap>`.

## 6. Integración con `ttk.Treeview`
Para listados tabulares con `tkinter.ttk.Treeview`, se aplica el estilo unificado `Dark.Treeview` configurado en `app.py`:
- `theme_use("clam")`
- Altura de fila: `rowheight=32`
- Color de selección: `background=COLORS["highlight"]`, `foreground=COLORS["text"]`

## 7. Directrices de UX y Responsividad
- Disposición de layouts mediante `pack()` o `grid()` con pesos bien configurados (`grid_columnconfigure`, `grid_rowconfigure`).
- Contenedores de desplazamiento: usar `ctk.CTkScrollableFrame` para listas dinámicas (mensajeros, servicios, historial).
- Diálogos y ventanas modales: centrado automático en pantalla o respecto a la ventana padre; capturar foco con `focus_force()`.
- Campos numéricos o de moneda: deben visualizarse alineados a la derecha y formateados con `fmt_moneda()`.
