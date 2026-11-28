---
name: python-desktop-architecture
description: Guía de arquitectura para la aplicación de escritorio en Python, organizando controladores principales, comunicación entre pestañas, inyección de dependencias y ciclo de vida de la UI.
---

# Skill: Arquitectura de la Aplicación de Escritorio Python

## 1. Propósito y Alcance
Esta habilidad define la estructura arquitectónica modular del proyecto `gestion-mensajeria`, guiando la interacción entre la ventana principal (`App` en `app.py`), las pestañas hijas en `ui/tabs/`, los diálogos modales en `ui/modals.py` y los servicios de base de datos y exportación en `database/`.

## 2. Cuándo Usar Esta Skill
- Al crear nuevas pestañas, vistas o módulos dentro del sistema.
- Al añadir eventos de comunicación cruzada entre pestañas (por ejemplo, cuando una acción en `tab_gestion` debe refrescar datos en `tab_facturas`, `tab_clientes` o `tab_finanzas`).
- Al refactorizar componentes o reorganizar responsabilidades entre archivos.

## 3. Cuándo No Usar
- Para cambios puramente estéticos (colores, espaciados), use `customtkinter-ui-design`.
- Para lógica interna de consultas SQL, use `sqlite-data-layer`.

## 4. Archivos Clave del Módulo
- `app.py`: Controlador central de la aplicación, inicialización de Tkinter/CustomTkinter y orquestación de tabs.
- `ui/tabs/tab_gestion.py`: Controlador de la pestaña de mensajeros y turnos.
- `ui/tabs/tab_clientes.py`: Controlador de la pestaña de directorio de clientes.
- `ui/tabs/tab_facturas.py`: Controlador de la pestaña de facturas y liquidaciones históricas.
- `ui/tabs/tab_finanzas.py`: Controlador de la pestaña de ingresos, egresos y balance.
- `ui/tabs/tab_turnero.py`: Componente de cola de turnos.
- `ui/modals.py`: Ventanas secundarias y diálogos modales.

## 5. Patrón de Comunicación Entre Pestañas
La aplicación utiliza un patrón de controlador mediador (`Mediator Pattern`):
1. La clase principal `App(ctk.CTk)` crea e instancia las pestañas:
   ```python
   self.tab_gestion = TabGestion(tab1, app_controller=self)
   self.tab_clientes = TabClientes(tab2)
   self.tab_facturas = TabFacturas(tab3)
   self.tab_finanzas = TabFinanzas(tab4)
   ```
2. Métodos de notificación en `App`:
   - `refresh_facturas()`: Invoca `reload_data()` en `tab_facturas` y `tab_finanzas`.
   - `refresh_gestion()`: Invoca `_cargar_mensajeros()` en `tab_gestion`.
   - `refresh_clientes()`: Invoca `reload_data()` en `tab_clientes`.
3. Evento al cambiar de pestaña (`_on_tab_switch`):
   - Cada vez que el usuario selecciona otra pestaña en `CTkTabview`, se desencadena la recarga fresca de datos desde SQLite mediante `reload_data()`.

## 6. Manejo de Ciclo de Vida y Ventanas Modales
- **Inicialización:** `db.init_db()` debe ejecutarse siempre antes de construir la interfaz o mostrar ventanas para garantizar que las tablas y columnas existan.
- **Acceso:** La ventana principal inicia oculta con `self.withdraw()` y se muestra `_ventana_login()`. Solo tras la validación de la contraseña se maximiza y presenta la ventana principal con `self.deiconify()`.
- **Modales:** Las ventanas emergentes (`CTkToplevel`) deben centrarse respecto a la ventana padre o a la pantalla y aplicar `grab_set()` con un retardo seguro (`after(100, modal.grab_set)`) para evitar bloqueos del hilo principal de eventos de Tkinter en Windows.

## 7. Criterios de Aceptación y Buenas Prácticas
- No crear variables globales mutables para compartir estado entre pestañas; usar métodos del `app_controller`.
- Mantener la separación de responsabilidades: los widgets de UI delegan la persistencia a las funciones de `database/database.py`.
- No bloquear el hilo principal de la UI (`mainloop`) con operaciones síncronas excesivamente pesadas.
