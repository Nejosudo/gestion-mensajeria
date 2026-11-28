# Auditoría del Proyecto — Sistema de Gestión de Mensajería

**Fecha de auditoría:** 2026-11-02  
**Ruta del repositorio:** `C:\Users\ASUS\Documents\soft creados\gestion-mensajeria`  
**Estado de auditoría:** COMPLETADA  

---

## 1. Resumen del Proyecto

El **Sistema de Gestión de Mensajería** es una aplicación de escritorio nativa para Windows desarrollada en **Python 3.14** utilizando la biblioteca gráfica moderna **CustomTkinter** (con extensiones de `tkinter.ttk`). Su objetivo central es la administración operativa y financiera de una empresa o central de mensajería y domicilios en Colombia (moneda COP).

Las capacidades principales incluyen:
- Control del ciclo de vida y cola de turnos de mensajeros (turnero FIFO con reordenamiento interactivo).
- Asignación de servicios de mensajería y domicilios con soporte para bonificaciones por cliente.
- Liquidación diaria/periódica de mensajeros con deducción automática de comisión empresarial (porcentaje configurable), descuento diario de aseo y reintegro de base de cambio prestada.
- Directorio y categorización de clientes con historial de servicios y estadísticas.
- Registro y reportería de facturas, ingresos, y gastos operativos.
- Exportación automatizada de reportes contables y liquidaciones a formato Microsoft Excel (`.xlsx`) mediante `openpyxl`.
- Sistema de control de acceso multinivel por contraseñas diferenciadas (login, operativa y seguridad granular por pestaña).
- Empaquetado ejecutable autocontenido para Windows vía `PyInstaller`.

---

## 2. Pila Tecnológica y Entorno Confirmado

| Componente | Tecnología / Versión | Fuente de Evidencia |
| :--- | :--- | :--- |
| **Lenguaje de Programación** | Python 3.14.0 (x64 Windows) | Ejecución CLI `python --version` |
| **Framework GUI Principal** | CustomTkinter >= 5.2.0 | `requirements.txt`, `app.py`, `ui/` |
| **Componentes UI Secundarios** | Tkinter standard, `tkinter.ttk` (tema `clam`) | `app.py`, `ui/tabs/` |
| **Extensiones UI** | `CTkMessagebox >= 2.5`, `CTkTable >= 1.1`, `tkcalendar >= 1.6.1` | `requirements.txt`, imports en `ui/tabs/` |
| **Motor de Base de Datos** | SQLite 3 (`sqlite3` built-in, WAL mode, foreign keys ON) | `database/database.py`, `mensajeria.db` |
| **Ubicación de Base de Datos** | `%APPDATA%\MensajeriaApp\mensajeria.db` | Función `_get_db_path()` en `database/database.py` |
| **Motor de Exportación** | `openpyxl >= 3.1.0` | `requirements.txt`, `database/exportador.py` |
| **Empaquetador de Distribución**| PyInstaller | `app.spec`, carpetas `build/` y `dist/` |
| **Control de Versiones** | Git (rama `main`, con cambios activos sin confirmar) | `git status`, `.gitignore` |

---

## 3. Arquitectura y Organización del Código

```text
gestion-mensajeria/
├── ANTIGRAVITY_MASTER_PROMPT.md # Prompt rector de gobernanza y auditoría
├── app.py                       # Punto de entrada principal y controlador de pestañas
├── app.spec                     # Especificación de compilación para PyInstaller
├── check_db.py                  # Script de diagnóstico de estructura SQLite
├── requirements.txt             # Dependencias de paquetes Python
├── .gitignore                   # Exclusiones de Git
├── core/
│   └── config.py                # Paleta de colores, formateo monetario COP y CTkToolTip
├── database/
│   ├── __init__.py              # Inicializador del paquete database
│   ├── database.py              # Capa de acceso a datos SQLite, esquema y migraciones
│   ├── exportador.py            # Generación de reportes Excel estilizados con openpyxl
│   └── mensajeria.db            # Archivo local de base de datos (0 bytes; BD activa en APPDATA)
├── imagenes/
│   ├── icono.ico                # Ícono de aplicación para Windows
│   └── icono.png                # Ícono en alta resolución
├── ui/
│   ├── modals.py                # Diálogos y ventanas modales (resumen, clientes, mensajeros, pass)
│   └── tabs/
│       ├── tab_gestion.py       # Pestaña 1: Control de mensajeros, turnero integrado y servicios
│       ├── tab_clientes.py      # Pestaña 2: Directorio de clientes, historial y filtros
│       ├── tab_facturas.py      # Pestaña 3: Historial de liquidaciones, filtros y exportación
│       ├── tab_finanzas.py      # Pestaña 4: Control financiero de ingresos, gastos y balances
│       └── tab_turnero.py       # Componente modular de gestión de cola de turnos
├── build/                       # Archivos intermedios de compilación PyInstaller
└── dist/                        # Binario ejecutable final (GestionMensajeria.exe)
```

### Flujo de Datos y Acoplamiento
- **Controlador Principal (`App` en `app.py`)**: Coordina el ciclo de vida de la aplicación, inicializa la base de datos (`db.init_db()`), valida el acceso con login y gestiona el widget `CTkTabview`.
- **Inyección de Dependencias**: Las pestañas reciben `app_controller` (`self`) para permitir la comunicación cruzada mediante eventos y métodos de refresco (`refresh_facturas()`, `refresh_gestion()`, `refresh_clientes()`).
- **Persistencia**: La capa `database/database.py` utiliza conexiones SQLite efímeras mediante `get_connection()` con modo WAL (`PRAGMA journal_mode=WAL;`) y llaves foráneas habilitadas (`PRAGMA foreign_keys=ON;`).

---

## 4. Matriz de Auditoría por Dimensiones

| Dimensión | Estado | Evidencia y Hallazgos |
| :--- | :--- | :--- |
| **4.1 Producto y Dominio** | `PRESENT` | Dominio de mensajería expreso en pesos colombianos (COP). Conceptos de mensajeros, asignación de servicios, turnero en base, liquidación con cálculo `(subtotal - comision - aseo - bonos - base)`, directorio de clientes y balance de caja. |
| **4.2 Arquitectura del Código** | `PRESENT` | Estructura modular dividida en `core`, `database` y `ui/tabs`. Interfaz orientada a objetos con herencia de widgets de `customtkinter`. |
| **4.3 UI / UX y Diseño Visual** | `PRESENT` | Sistema de tokens de color centralizado en `core/config.py` (`COLORS`). Interfaz en modo claro moderno (`light`), fuentes Segoe UI/Arial, tooltips personalizados y microinteracciones en tarjetas. |
| **4.4 Frontend / Cliente Desktop** | `PRESENT` | Aplicación nativa de escritorio construida sobre CustomTkinter y Tkinter. Gestión de eventos y foco mediante enlaces de teclado (`<Return>`, `<KeyRelease>`) y temporizadores debounce (`after`). |
| **4.5 Backend y Servicios** | `PRESENT` | Lógica embebida en backend local Python (`database.py` y `exportador.py`). No existe API REST ni capa de red externa; operación 100% local y offline. |
| **4.6 Base de Datos y Datos** | `PRESENT` | Motor SQLite local en `%APPDATA%\MensajeriaApp\mensajeria.db`. Tablas: `Mensajeros`, `Servicios`, `Liquidaciones`, `Gastos`, `Clientes`, `Turnero`, `Configuracion`, `GruposClientes`, `GrupoClienteRel`. Sistema de migraciones condicionales dentro de `init_db()`. |
| **4.7 Autenticación y Seguridad** | `PRESENT` | Sistema de contraseñas de tres niveles almacenadas en la tabla `Configuracion`: 1. Login inicial, 2. Contraseña Operativa (para ajustes críticos como porcentaje y aseo), 3. Contraseñas opcionales por pestaña (`tab_gestion`, `tab_clientes`, etc.). Diálogos de desafío mediante `pedir_contrasena()`. |
| **4.8 Calidad y Pruebas** | `NOT PRESENT` | No existía suite de pruebas automatizadas (`pytest` o `unittest`). La verificación dependía de pruebas manuales y scripts ad-hoc como `check_db.py`. |
| **4.9 Operaciones y Empaquetado**| `PRESENT` | Configuración completa en `app.spec` para PyInstaller. Generación de ejecutable de un solo archivo `dist/GestionMensajeria.exe` incorporando assets de CustomTkinter y CTkMessagebox. |
| **4.10 Salud General del Código** | `PRESENT` | Código fuente compila limpiamente bajo Python 3.14 (`py_compile`). Existen modificaciones de trabajo en curso no confirmadas en Git que deben ser respetadas sin alteración. |

---

## 5. Verificaciones de Línea Base y Comandos

| Verificación | Comando Ejecutado | Resultado | Notas |
| :--- | :--- | :--- | :--- |
| Versión de Runtime | `python --version` | **PASS** | Python 3.14.0 instalado y funcional en el entorno. |
| Compilación de Sintaxis | `python -m py_compile app.py core/config.py database/database.py database/exportador.py ui/modals.py ui/tabs/*.py` | **PASS** | Todos los 10 módulos fuente en Python compilaron sin errores de sintaxis. |
| Conexión a Base de Datos | `python check_db.py` | **PASS** | Acceso exitoso a `%APPDATA%\MensajeriaApp\mensajeria.db`, lectura de esquema y tablas. |
| Inspección de Tablas SQLite | Consulta `sqlite_master` | **PASS** | 9 tablas de dominio confirmadas e inicializadas en SQLite. |
| Estado del Repositorio | `git status` | **PASS** | 10 archivos modificados previamente por el usuario, sin cambios confirmados. El árbol de trabajo se preserva intacto. |
| Pruebas Unitarias | N/A | **NOT APPLICABLE** | El repositorio original carece de tests automatizados configurados. |

---

## 6. Riesgos y Recomendaciones Identificadas

1. **Riesgo de Concurrencia en SQLite**: SQLite opera en modo WAL con `foreign_keys=ON`, lo cual es ideal para aplicación monousuario de escritorio. Debe mantenerse el cierre disciplinado de conexiones en cada función auxiliar.
2. **Almacenamiento de Contraseñas**: Las contraseñas se almacenan en texto plano en la tabla `Configuracion` de SQLite local. Para una aplicación de escritorio cerrada es funcional, pero debe evitarse la exposición de estos valores en reportes o logs.
3. **Manejo de Errores de UI**: Algunas operaciones de fecha y conversión numérica dependen de bloques `try/except` que capturan excepciones genéricas. Se recomienda estandarizar validaciones antes de operar la base de datos.
4. **Ausencia de Pruebas Automatizadas**: Para futuras modificaciones, es indispensable implementar pruebas de regresión en modo headless para la capa de base de datos y lógica financiera.
