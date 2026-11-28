# Instituto Universitario de la Paz — UNIPAZ
## Escuela de Ingeniería y Ciencias Aplicadas
### Estudio de Viabilidad y Planificación de Software
**Proyecto:** Sistema de Gestión y Liquidación de Mensajería y Domicilios  
**Integrantes:**  
- Yon Alex Jaraba León  
- Juan Sebastián Rincón Giraldo  

---

# Contenido
1. [Viabilidad](#1-viabilidad)  
   1.1 [Viabilidad técnica](#11-viabilidad-técnica)  
   1.2 [Viabilidad económica](#12-viabilidad-económica)  
   1.3 [Viabilidad operativa](#13-viabilidad-operativa)  
   1.4 [Viabilidad legal](#14-viabilidad-legal)  
   1.5 [Matriz básica de riesgos](#15-matriz-básica-de-riesgos)  
2. [Planificación](#2-planificación)  
   2.1 [Requisitos funcionales y no funcionales](#21-requisitos-funcionales-y-no-funcionales)  
   2.2 [Diseño de interfaz](#22-diseño-de-interfaz)  
   2.3 [Versiones de herramientas y dependencias](#23-versiones-de-herramientas-y-dependencias)  
3. [Desarrollo y monitoreo](#3-desarrollo-y-monitoreo)  

---

# 1. Viabilidad

## 1.1 Viabilidad técnica

### ¿Qué tipo de solución desarrollarán?
Aplicación nativa de escritorio para entorno Windows (con compatibilidad de diseño para macOS y Linux), empaquetada como ejecutable binario autónomo e independiente (`.exe`), con persistencia local robusta y generación directa de reportes contables en hojas de cálculo Microsoft Excel.

### Stack tecnológico propuesto
- **Lenguaje:** Python 3.14.0 (x64)
- **Interfaz Gráfica (GUI):** CustomTkinter (modo claro/oscuro dinámico, widgets modernos con esquinas redondeadas) complementado con `tkinter.ttk` (tema `clam`) para visualización avanzada de datos en árbol/tabla (`Treeview`).
- **Librerías de interfaz complementarias:** `CTkMessagebox` (diálogos y alertas visuales), `CTkTable` (tablas adaptables), `tkcalendar` (calendarios interactivos tipo `DateEntry`).
- **Base de Datos y Persistencia:** SQLite 3 integrado con motor WAL (*Write-Ahead Logging*) y llaves foráneas activadas (`PRAGMA foreign_keys = ON`), almacenada en el directorio Roaming del sistema operativo (`%APPDATA%\MensajeriaApp\mensajeria.db`).
- **Motor de Reportes:** `openpyxl` (creación y estilización tipográfica, cromática y contable de libros Excel `.xlsx`).
- **Empaquetado y Distribución:** `PyInstaller` con archivo de especificación personalizado (`app.spec`), recolector de assets nativos y modo ventana sin terminal (`console=False`).
- **Control de Versiones y Diseño:** Git, GitHub y Figma.

### ¿El equipo domina esa tecnología?
El equipo cuenta con dominio consolidado en programación orientada a objetos en Python, desarrollo de interfaces gráficas reactivas con Tkinter/CustomTkinter, modelado relacional y transaccional en SQL, y flujos de automatización de reportes ofimáticos.

### ¿Se requieren herramientas adicionales?
- **Control de versiones:** Git y repositorio central en GitHub.
- **Entorno de compilación:** PyInstaller con UPX (*Ultimate Packer for eXecutables*) para compresión del binario.
- **Asistencia inteligente de código:** Antigravity (Google DeepMind) y modelos LLM (Gemini 3.8 / GPT) bajo el enfoque SDD (*Spec-Driven Development*).
- **Herramienta de gestión:** Tablero Kanban en Trello.

### ¿Existen limitaciones técnicas?
- Rendimiento del renderizado de `Treeview` de Tkinter ante listados de más de 10.000 filas concurrentes (mitigado mediante paginación o filtrado por fechas predeterminado).
- Concurrencia de múltiples operadores simultáneos al estar concebido como sistema monousuario de escritorio en caja/despacho central con base de datos local SQLite.

---

## 1.2 Viabilidad económica

### Horas hombre estimadas
- **60 horas hombre** en total entre los dos desarrolladores (30 horas por desarrollador), con una tarifa estimada de **30.000 COP** por hora:
  $$\text{Costo Horas Hombre} = 60 \times 30.000 = 1.800.000\text{ COP}$$

### Licencias de software y servicios
- **0 COP en licencias de software:** La totalidad del stack tecnológico (Python, CustomTkinter, SQLite, openpyxl, PyInstaller, Git) es de código abierto (*open source*) bajo licencias permisivas (MIT, PSF, BSD, Apache 2.0).
- **Persistencia local sin costos de nube:** Al operar con base de datos SQLite embebida, la empresa no incurre en costos mensuales recurrentes de servidores, hosting o instancias de bases de datos como PostgreSQL/Supabase.

### Herramientas de desarrollo e IA
- Crédito de asistencia inteligente y herramientas de análisis técnico presupuestado en **70.000 COP**.

### ¿El beneficio supera el costo?
Considerando el presupuesto comercial estándar que una empresa de mensajería y domicilios destina a la adquisición de un software a medida (aproximadamente **3.500.000 COP** a **4.500.000 COP**), el costo real de desarrollo proyectado (**1.870.000 COP**) representa un ahorro superior al 50%.  
El beneficio operativo es inmediato: elimina el descuadre de caja diario, automatiza en segundos la liquidación manual de decenas de mensajeros (que antes consumía entre 1 y 2 horas al cierre de jornada) y evita fugas de dinero por préstamos de base o comisiones mal calculadas.

### ¿Es sostenible?
Sí, es altamente sostenible. Al no existir costos de suscripción en la nube ni cargos por número de transacciones, los gastos de mantenimiento anual se limitan únicamente al soporte preventivo y copias de seguridad del archivo `.db`, estimados en aproximadamente **500.000 COP al año**.

---

## 1.3 Viabilidad operativa

### ¿Los usuarios finales podrán usar el sistema?
Sí. El usuario final principal es el despachador, cajero o administrador de la central de mensajería. La interfaz fue diseñada de forma visual, limpia y con terminología cotidiana del negocio de envíos ("Mensajeros", "Turnero", "Servicios", "Base", "Aseo", "Comisión", "Liquidación").

### ¿Requiere capacitación?
La capacitación requerida es mínima (inferior a 2 horas). Cada botón crítico posee indicadores visuales de color según su impacto (verde para acciones positivas, rojo para pagos/eliminación, azul para operaciones neutras), y todos los controles compactos cuentan con globos de ayuda flotantes (`CTkToolTip`) que explican su función al posar el cursor.

### ¿Reemplaza procesos manuales?
Reemplaza integralmente los siguientes procesos manuales tradicionales:
1. Anotación en cuadernos de los turnos de llegada de los mensajeros (cola FIFO).
2. Cálculo manual con calculadora de las carreras o servicios asignados a cada mensajero.
3. Descuento manual del porcentaje de la empresa (20%), la cuota fija diaria de aseo y la base de efectivo prestada.
4. Redacción manual de recibos de liquidación y elaboración tardía de informes contables mensuales para la administración.

### ¿La organización está preparada para implementarlo?
Sí. Cualquier empresa o agencia de mensajería con una flota de entre 5 y 100 mensajeros activos que disponga de al menos un computador con Windows 10 o Windows 11 está en capacidad operativa inmediata de ejecutar el sistema sin requerimientos de hardware especiales ni conexión obligatoria a Internet.

---

## 1.4 Viabilidad legal

### Protección de datos personales (Ley 1581 de 2012)
Aplica plenamente en la República de Colombia para la información almacenada en el sistema correspondiente a clientes (nombres, números telefónicos y direcciones de entrega) y mensajeros (cédula, nombre, teléfono). Al almacenarse localmente en la máquina de la empresa (`%APPDATA%\MensajeriaApp\mensajeria.db`), no existe transferencia internacional de datos a servidores externos, reforzando la soberanía y custodia directa por parte del responsable del tratamiento.

### Marco comercial y laboral de mensajería (Código de Comercio y normativa Mintic)
El software cumple con los principios de trazabilidad exigidos en la prestación de servicios postales y de mensajería expresa en Colombia:
- Emisión de soportes detallados de servicios prestados con fecha, hora, cliente y valor.
- Liquidación clara y transparente de honorarios o comisiones devengadas por los mensajeros domiciliarios, descontando rubros previamente pactados (aseo diario y bases de cambio).
- Historial inmutable de liquidaciones cerradas para efectos contables y de auditoría tributaria.

### Derechos de autor del software
El software y su código fuente son desarrollados por los autores (**Yon Alex Jaraba León** y **Juan Sebastián Rincón Giraldo**), otorgándose la licencia de uso comercial exclusivo o implementación a favor de la empresa beneficiaria.

### Uso de librerías open source
No se emplean componentes comerciales de código cerrado. Todo el ecosistema de dependencias se distribuye bajo licencias de código abierto compatibles con software final de escritorio (CustomTkinter: MIT; openpyxl: MIT; Python: PSF License; SQLite: Dominio Público).

---

## 1.5 Matriz básica de riesgos

### Tabla 1. Matriz de riesgos del proyecto
| ID | Riesgo | Categoría | Prob. | Impacto | Nivel | Clasificación | Estrategia | Plan de respuesta | Responsable |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **#1** | Corrupción o pérdida accidental del archivo SQLite local | Técnica | 2 | 5 | 10 | **Medio** | Mitigar | Activar modo WAL (`PRAGMA journal_mode=WAL;`), forzar llaves foráneas y crear rutinas de exportación a Excel periódicas | Desarrollador de Datos |
| **#2** | Acceso no autorizado o borrado malintencionado de liquidaciones | Seguridad | 3 | 5 | 15 | **Alto** | Mitigar | Implementar sistema de doble contraseña (login y contraseña operativa de seguridad) para acciones destructivas | Líder de Seguridad |
| **#3** | Descuadre de cuentas por doble liquidación de un mismo servicio | Negocio | 2 | 4 | 8 | **Medio** | Evitar | Restricción atómica en base de datos: asociar `liquidacion_id` en una transacción SQL atómica | Desarrollador Backend |
| **#4** | Bloqueo o desajuste de la cola de turnero por salida abrupta de mensajeros | Operativa | 3 | 3 | 9 | **Medio** | Mitigar | Proveer botón de liberación rápida y reordenamiento interactivo en la cola de turnos | Desarrollador UI |
| **#5** | Incompatibilidad de librerías y assets al compilar el ejecutable con PyInstaller | Técnica | 3 | 4 | 12 | **Alto** | Mitigar | Configurar `app.spec` con rutas explícitas de `customtkinter/assets`, `CTkMessagebox/icons` e imports ocultos de `babel.numbers` | Líder de Empaquetado |
| **#6** | Modificaciones accidentales de código sin especificación previa | Alcance | 2 | 4 | 8 | **Medio** | Mitigar | Implementar metodología obligatoria Spec-First (SDD) con auditoría permanente en `specs/` y `AGENTS.md` | Líder de Proyecto |

### Niveles de riesgo
| Rango | Nivel de riesgo |
| :---: | :--- |
| **1 – 5** | Bajo |
| **6 – 10** | Medio |
| **11 – 15** | Alto |
| **16 – 25** | Crítico |

---

# 2. Planificación

## 2.1 Requisitos funcionales y no funcionales

### Tabla 2. Requisitos funcionales
| ID | Módulo | Prioridad | Actor | Descripción |
| :--- | :--- | :---: | :--- | :--- |
| **RF-001** | Autenticación | Alta | Operador / Administrador | Iniciar sesión en el sistema mediante pantalla de acceso restringido con contraseña general. |
| **RF-002** | Seguridad | Alta | Administrador | Gestionar contraseña operativa independiente para proteger la configuración, porcentajes y eliminaciones críticas. |
| **RF-003** | Seguridad | Media | Administrador | Asignar contraseñas opcionales de protección por pestaña individual (`tab_gestion`, `tab_clientes`, `tab_facturas`, `tab_finanzas`). |
| **RF-004** | Mensajeros | Alta | Operador | Registrar nuevos mensajeros con nombre, teléfono y base de efectivo inicial. |
| **RF-005** | Mensajeros | Alta | Operador | Editar datos personales del mensajero o actualizar su base de cambio en tiempo real. |
| **RF-006** | Mensajeros | Alta | Operador | Eliminar mensajero del sistema con validación previa de contraseña de seguridad. |
| **RF-007** | Turnero | Alta | Operador | Encolar mensajeros a la cola de turnos en base (FIFO) y consultar su posición de despacho. |
| **RF-008** | Turnero | Alta | Operador | Reordenar o retirar mensajeros de la cola de turnero o limpiar toda la cola mediante botón de acción rápida. |
| **RF-009** | Servicios | Alta | Operador | Registrar servicios para el mensajero activo indicando valor, descripción, cliente asociado y bonos opcionales. |
| **RF-010** | Servicios | Alta | Operador | Eliminar o editar un servicio asignado antes de que haya sido liquidado. |
| **RF-011** | Liquidación | Alta | Operador | Calcular la liquidación automática: subtotal de servicios, deducción del porcentaje empresarial, aseo diario, reintegro de base y bonos. |
| **RF-012** | Liquidación | Alta | Operador | Presentar ventana modal de resumen (`VentanaResumen`) antes de consolidar el pago definitivo al mensajero. |
| **RF-013** | Liquidación | Alta | Administrador | Revertir o eliminar una liquidación previa, retornando automáticamente los servicios vinculados al estado pendiente. |
| **RF-014** | Clientes | Alta | Operador | Registrar nuevos clientes en el directorio con nombre comercial, teléfono y dirección física. |
| **RF-015** | Clientes | Media | Operador | Buscar clientes en tiempo real con filtrado interactivo por nombre y sugerencias de autocompletado en servicios. |
| **RF-016** | Clientes | Media | Operador | Consultar historial de servicios y volumen facturado por cada cliente con filtros rápidos (Hoy, Semana, Mes, Todo). |
| **RF-017** | Facturas / Informes | Alta | Administrador | Visualizar el historial completo de liquidaciones con desglose de servicios, comisiones, retenciones y neto pagado. |
| **RF-018** | Facturas / Informes | Alta | Administrador | Filtrar liquidaciones por periodos predeterminados o por rango de fechas mediante calendario interactivo (`DateEntry`). |
| **RF-019** | Exportación | Alta | Administrador | Exportar el reporte de liquidaciones a formato Microsoft Excel (`.xlsx`) con estilos profesionales y moneda COP. |
| **RF-020** | Exportación | Media | Administrador | Exportar la lista de servicios pendientes por cobrar a hoja de cálculo Excel. |
| **RF-021** | Finanzas | Alta | Administrador | Registrar gastos operativos diarios de la empresa especificando concepto, monto y fecha. |
| **RF-022** | Finanzas | Alta | Administrador | Visualizar tarjetas KPI de resumen financiero: Ingresos por comisiones/aseo, Gastos totales y Balance neto consolidado. |
| **RF-023** | Configuración | Alta | Administrador | Configurar globalmente el porcentaje de ganancia de la empresa y la tarifa fija diaria de aseo por mensajero. |

---

### Tabla 3. Requisitos no funcionales
| ID | Categoría | Prioridad | Descripción |
| :--- | :--- | :---: | :--- |
| **RNF-001** | Seguridad | Alta | **Control de acceso multinivel:** La aplicación protege el acceso inicial, la configuración general y la eliminación de registros mediante contraseñas cifradas y modales de confirmación con `show="*"`. |
| **RNF-002** | Rendimiento | Alta | **Tiempo de respuesta inmediato:** La apertura de modales, el registro de servicios y la búsqueda reactiva de mensajeros y clientes responden en menos de 100 ms gracias al modo WAL de SQLite. |
| **RNF-003** | Disponibilidad | Alta | **Operación 100% Offline:** El sistema opera íntegramente de manera local sin depender de conexión a Internet ni de servidores externos. |
| **RNF-004** | Integridad de Datos | Alta | **Transaccionalidad ACID y llaves foráneas:** Las liquidaciones y eliminaciones se ejecutan de forma atómica (`conn.commit()` / `conn.rollback()`) con `PRAGMA foreign_keys = ON;`. |
| **RNF-005** | Usabilidad | Alta | **Diseño ergonómico y coherente:** Empleo de una paleta unificada de colores (`COLORS`), fuentes legibles (Segoe UI / Arial) y tooltips en todos los botones de íconos mediante `CTkToolTip`. |
| **RNF-006** | Compatibilidad | Alta | **Ejecutable autónomo para Windows:** Empaquetado completo en un archivo binario `.exe` que incluye todas sus dependencias y assets sin requerir instalación previa de Python. |
| **RNF-007** | Mantenibilidad | Alta | **Arquitectura modular y desacoplada:** Estructura organizada en paquetes independientes (`core/`, `database/`, `ui/`, `ui/tabs/`), facilitando expansiones sin efectos secundarios. |
| **RNF-008** | Interoperabilidad | Alta | **Compatibilidad nativa con Excel:** Los reportes generados con `openpyxl` son 100% compatibles con Microsoft Excel, Google Sheets y LibreOffice Calc. |
| **RNF-009** | Recuperabilidad | Media | **Localización estándar de datos:** Base de datos ubicada en la carpeta oficial del sistema (`%APPDATA%\MensajeriaApp\mensajeria.db`), facilitando rutinas de copia y respaldo por parte del usuario. |
| **RNF-010** | Trazabilidad | Media | **Gobernanza Spec-First y registro de auditoría:** Todo cambio técnico se documenta previamente en `specs/` y las liquidaciones preservan la relación histórica de servicios. |

---

## 2.2 Diseño de interfaz

El sistema cuenta con una arquitectura de interfaz moderna en modo claro basada en tarjetas redondeadas (*cards*), diseñada para maximizar la agilidad del operador en despachos de alto tráfico:

1. **Pantalla de Acceso Restringido (`_ventana_login`):**  
   Ventana modal flotante centrada en pantalla que impide el acceso no autorizado a los datos del sistema. Solicita la clave general de ingreso y valida de forma instantánea contra la tabla `Configuracion`.

2. **Ventana Principal (`App`) y Encabezado Global:**  
   Cabecera permanente superior que presenta la identidad institucional, fecha y reloj en tiempo real, junto con el botón de acceso al panel de **Configuración de Seguridad** protegido por clave operativa. Contiene el contenedor central por pestañas `CTkTabview`:

3. **Pestaña 1: Gestión de Mensajeros y Servicios (`TabGestion`):**  
   Diseño organizado en 3 columnas complementarias:
   - *Columna Izquierda (Mensajeros):* Directorio con buscador en tiempo real, botón para crear nuevo mensajero, listado de tarjetas interactivas con estado, teléfono, base actual editable y opciones de gestión.
   - *Columna Central (Servicios del Mensajero Seleccionado):* Panel dinámico donde se ingresan las carreras y domicilios realizados por el mensajero activo, con selector de clientes autocompletable, casillas para bonificaciones y botón de liquidación inmediata.
   - *Columna Derecha (Turnero en Base):* Cola interactiva de turnos de llegada de mensajeros (FIFO), mostrando la posición de salida de cada conductor y botón para vaciar la cola al cierre de jornada.

4. **Pestaña 2: Directorio y Gestión de Clientes (`TabClientes`):**  
   Panel dedicado a los clientes corporativos y recurrentes. Dispone de buscador ágil con debounce, filtros rápidos por periodo (Hoy, Esta Semana, Este Mes, Todo el Historial), botón para agregar nuevos clientes y tarjetas que exponen el volumen de servicios solicitados e ingresos generados.

5. **Pestaña 3: Facturas e Historial de Liquidaciones (`TabFacturas`):**  
   Módulo de reportería y consulta contable. Incluye barra de filtros temporales y selector de fechas mediante calendario desplegable `DateEntry`. Muestra una tabla estructurada (`Treeview` estilizado con tema `clam`) con el desglose de cada liquidación: identificador, mensajero, fecha, cantidad de servicios, subtotal, comisión retenida, aseo, base y neto liquidado, acompañada del botón principal de **Exportar a Excel**.

6. **Pestaña 4: Control de Finanzas, Ingresos y Gastos (`TabFinanzas`):**  
   Panel financiero con 3 tarjetas KPI destacadas en la parte superior:
   - *Total Ingresos (Verde):* Ganancia real percibida por la empresa (comisiones + cuota de aseo - bonos otorgados).
   - *Total Gastos Operativos (Rojo):* Egresos de caja registrados para mantenimiento, suministros o servicios.
   - *Balance Neto (Azul/Rojo):* Utilidad neta resultante de la operación en el periodo seleccionado.  
   Incluye formulario para asentar nuevos egresos y tabla con historial detallado de gastos.

7. **Modal de Resumen de Liquidación (`VentanaResumen` en `ui/modals.py`):**  
   Diálogo de confirmación que desglosa detalladamente antes de efectuar el desembolso: servicios totales, subtotal generado, valor neto a entregar al mensajero (destacado en rojo) y la ganancia neta exacta para la empresa.

8. **Panel Modal de Configuración de Seguridad:**  
   Ventana con scroll que permite modificar la contraseña de inicio, la contraseña operativa, fijar contraseñas de bloqueo por pestaña individual y actualizar los valores base de comisión porcentual empresarial y cuota de aseo diario.

---

## 2.3 Versiones de herramientas y dependencias

### Tabla 4. Stack tecnológico y dependencias del proyecto
| Dependencia | Versión | Descripción |
| :--- | :---: | :--- |
| **Python** | 3.14.0 | Entorno de ejecución y lenguaje de programación principal del software. |
| **customtkinter** | >= 5.2.0 | Framework GUI moderno sobre Tkinter con soporte nativo de estilos claros/oscuros, bordes redondeados y renderizado fluido. |
| **tkinter / tkinter.ttk** | Integrado (vía Python) | Motor gráfico nativo de ventanas y tablas de datos avanzadas (`Treeview` con tema personalizado `clam`). |
| **CTkMessagebox** | >= 2.5 | Biblioteca de ventanas modales estilizadas de información, advertencia, error y confirmación. |
| **CTkTable** | >= 1.1 | Componente complementario para renderizado reactivo de celdas y matrices en CustomTkinter. |
| **tkcalendar** | >= 1.6.1 | Selector visual de calendarios tipo *Datepicker* (`DateEntry`) para filtrado de fechas en informes. |
| **openpyxl** | >= 3.1.0 | Librería para la generación, diseño cromático, estilización de bordes y exportación automatizada de reportes a Microsoft Excel (`.xlsx`). |
| **SQLite 3** | 3.x (Integrado en Python) | Motor de base de datos relacional local embebido, operando en modo WAL y con soporte transaccional completo. |
| **PyInstaller** | 6.x | Herramienta de compilación y empaquetado para generar el ejecutable binario autónomo para Windows (`GestionMensajeria.exe`). |
| **Git** | 2.x | Sistema de control de versiones distribuido para la gestión y trazabilidad del código fuente. |

---

# 3. Desarrollo y monitoreo

El desarrollo del **Sistema de Gestión de Mensajería** se fundamentó en la combinación de la metodología ágil **Kanban** y el enfoque de ingeniería **SDD (*Spec-Driven Development* o Desarrollo Guiado por Especificaciones)**, asistido por la suite de agentes inteligentes de **Google DeepMind (Antigravity)**.

Bajo este esquema de trabajo, antes de escribir o modificar una sola línea de código en los módulos `.py`, se elaboró rigurosamente una especificación técnica en disco dentro del directorio `specs/changes/YYYY-MM-DD-<slug>/specs.md` basada en la plantilla oficial [`specs/templates/specs-template.md`](file:///specs/templates/specs-template.md). Esta especificación definió con exactitud:
1. Comportamiento actual del código citando rutas exactas de archivos y funciones.
2. Comportamiento deseado con delimitación estricta de **Metas** y **No-Metas**.
3. Habilidades técnicas (`skills`) aplicables del proyecto.
4. Criterios de aceptación objetivos con casillas de verificación comprobables.
5. Plan de verificación con comandos ejecutables reales.

### Tablero Kanban y Flujo de Estados
El flujo de trabajo se organizó en 4 columnas operativas:
- **Backlog:** Tareas y requerimientos identificados, estructurados y especificados previamente en archivos `specs.md`.
- **En proceso (Desarrollo):** Construcción de los módulos e interfaces por parte de los desarrolladores (**Yon Alex Jaraba León** y **Juan Sebastián Rincón Giraldo**).
- **Testing (Verificación):** Comprobación de la funcionalidad construida frente a los criterios de aceptación de la especificación mediante pruebas estáticas de sintaxis con `py_compile`, pruebas de conexión con `check_db.py` y validación de interfaces.
- **Hecho (Completado):** Tareas aprobadas con pruebas verificadas registradas en la especificación y catálogo actualizado.

```text
[Backlog: specs.md redactado] ──► [En Proceso: Código .py] ──► [Testing: py_compile / check_db] ──► [Hecho: specs.md VERIFIED]
```

---

## Fases del Proyecto

### Tabla 5. Fases de planeación y desarrollo
| Fase | Objetivo | Entregable | Evidencia en el Repositorio |
| :---: | :--- | :--- | :--- |
| **1** | **Auditoría e Infraestructura Base** | Diagnóstico del código existente, reglas y suite de skills | `docs/project-audit.md`, `AGENTS.md`, `.agents/skills/` |
| **2** | **Modelado de Datos y Persistencia** | Esquema relacional SQLite, índices y migraciones idempotentes | `database/database.py`, `check_db.py` |
| **3** | **Capa Central y Utilidades UI** | Paleta de colores `COLORS`, formateador COP y tooltips | `core/config.py` |
| **4** | **Construcción de Módulos Operativos** | Control de mensajeros, cola de turnero y registro de carreras | `ui/tabs/tab_gestion.py`, `ui/tabs/tab_turnero.py` |
| **5** | **Directorio de Clientes y Agrupaciones** | Módulo de clientes con autocompletado y filtros de periodo | `ui/tabs/tab_clientes.py` |
| **6** | **Liquidaciones y Exportación Contable** | Modal de resumen, cálculo de comisiones y reporte Excel | `ui/modals.py`, `database/exportador.py`, `ui/tabs/tab_facturas.py` |
| **7** | **Módulo Financiero y Caja** | Registro de gastos y tarjetas KPI de ingresos y balance | `ui/tabs/tab_finanzas.py` |
| **8** | **Seguridad y Control de Acceso** | Login inicial, clave operativa y bloqueo por pestaña | `app.py`, `ui/modals.py` |
| **9** | **Empaquetado y Distribución Windows** | Configuración PyInstaller y compilado ejecutable `.exe` | `app.spec`, `dist/GestionMensajeria.exe` |

---

## Capas del Proyecto

### Tabla 6. Arquitectura modular y responsabilidades
| Capa | Carpeta / Archivo | Responsabilidad |
| :--- | :--- | :--- |
| **Punto de Entrada / Controlador** | `app.py` | Inicialización de ventana principal, ciclo de vida, login y orquestación de tabs. |
| **Núcleo y Configuración** | `core/config.py` | Definición de tokens de diseño (`COLORS`), formato monetario COP y widget `CTkToolTip`. |
| **Vistas Principales (Tabs)** | `ui/tabs/` | Implementación de las 4 pestañas de trabajo: `tab_gestion`, `tab_clientes`, `tab_facturas` y `tab_finanzas`. |
| **Componentes de Turnero** | `ui/tabs/tab_turnero.py` | Componente visual y lógica interactiva de la cola de turnos en base. |
| **Ventanas Modales y Diálogos** | `ui/modals.py` | Diálogos de confirmación de liquidación, formularios de clientes y verificación de contraseñas. |
| **Acceso a Datos (Persistencia)** | `database/database.py` | Conexión SQLite en modo WAL, sentencias SQL, transacciones atómicas y migraciones en `init_db()`. |
| **Motor de Exportación** | `database/exportador.py` | Creación y formato visual de libros Microsoft Excel `.xlsx` con `openpyxl`. |
| **Diagnóstico y Chequeo** | `check_db.py` | Script de verificación estática de tablas y columnas en la base de datos local. |
| **Especificación de Compilación** | `app.spec` | Declaración de recursos gráficos, librerías ocultas y configuración de empaquetado para PyInstaller. |
| **Gobernanza y Skills** | `.agents/skills/`, `docs/`, `specs/` | Sistema de habilidades técnicas específicas del proyecto y especificaciones de cambio. |

---

## Modelo Financiero y Fórmulas del Dominio

Las reglas de liquidación matemática aplicadas en el sistema garantizan la exactitud contable al cierre de cada turno:

$$\text{Subtotal Servicios} = \sum_{i=1}^{n} \text{valor\_servicio}_i$$

$$\text{Comisión Empresa} = \text{Subtotal Servicios} \times \left( \frac{\text{porcentaje\_empresa}}{100} \right)$$

$$\text{Descuento Aseo} = \text{valor\_aseo diario (fijo, ej. \$1.000 COP)}$$

$$\text{Total Bonos} = \sum_{j=1}^{m} \text{valor\_bono}_j$$

$$\text{Neto a Pagar al Mensajero} = \text{Subtotal Servicios} - \text{Comisión Empresa} - \text{Descuento Aseo} + \text{Total Bonos} - \text{Base Prestada}$$

$$\text{Ganancia Neta Empresa} = \text{Comisión Empresa} + \text{Descuento Aseo} - \text{Total Bonos}$$

$$\text{Balance Neto del Periodo} = \sum \text{Ganancias Empresa (Liquidaciones)} - \sum \text{Gastos Operativos}$$

---

## Evidencias de Código del Proyecto

### 1. Conexión SQLite con modo WAL y llaves foráneas (`database/database.py`)
```python
def get_connection() -> sqlite3.Connection:
    """Crea y retorna una conexión a la base de datos."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn
```

### 2. Transacción de Liquidación Atómica (`database/database.py`)
```python
def liquidar_mensajero(mensajero_id: int, subtotal: float, comision: float,
                       descuento_aseo: float, base_prestada: float,
                       neto_mensajero: float, total_bonos: float = 0) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    # 1. Registrar la liquidación
    cursor.execute("""
        INSERT INTO Liquidaciones (mensajero_id, mensajero_nombre, mensajero_telefono,
                                   fecha, subtotal_servicios, comision_empresa,
                                   descuento_aseo, base_prestada, total_bonos, neto_mensajero)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (...))
    liq_id = cursor.lastrowid
    # 2. Asociar los servicios pendientes a la liquidación
    cursor.execute("UPDATE Servicios SET liquidacion_id=? WHERE mensajero_id=? AND liquidacion_id IS NULL",
                   (liq_id, mensajero_id))
    # 3. Remover mensajero de la cola de turnero
    cursor.execute("DELETE FROM Turnero WHERE mensajero_id=?", (mensajero_id,))
    conn.commit()
    conn.close()
    return liq_id
```

### 3. Generación Profesional de Reportes en Excel (`database/exportador.py`)
```python
def exportar_liquidaciones(datos: list[dict], ruta_destino: str | None = None) -> str:
    wb = Workbook()
    ws = wb.active
    ws.title = "Liquidaciones"
    header_fill = PatternFill(start_color="1a1a2e", end_color="1a1a2e", fill_type="solid")
    header_font = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
    
    headers = ["ID", "Mensajero", "Teléfono", "Fecha", "N° Servicios", 
               "Subtotal Servicios", "Comisión (20%)", "Aseo", "Base Prestada", 
               "Neto Mensajero", "Ganancia Empresa", "Domicilios"]
    # ... Inserción con autoajuste de ancho y bordes finos ...
    wb.save(ruta_destino)
    return ruta_destino
```

### 4. Empaquetado PyInstaller con Inclusión de Assets (`app.spec`)
```python
ctk_dir = os.path.dirname(customtkinter.__file__)
mb_dir = os.path.dirname(CTkMessagebox.__file__)
datas = [
    (os.path.join(ctk_dir, 'assets'), 'customtkinter/assets'),
    (os.path.join(mb_dir, 'icons'), 'CTkMessagebox/icons'),
    ('imagenes', 'imagenes'),
]
hiddenimports = ['customtkinter', 'CTkMessagebox', 'database', 'openpyxl', 'tkcalendar', 'babel.numbers']
```

---

## Métricas del Proyecto

### Código y Estructura
| Métrica | Valor Confirmado |
| :--- | :---: |
| Archivos fuente en Python (`.py`) | 12 |
| Total de líneas de código Python (`.py`) | 5.552 |
| Archivo de mayor extensión (`tab_gestion.py`) | 1.128 líneas |
| Módulo de persistencia relacional (`database.py`) | 919 líneas |
| Módulo de clientes (`tab_clientes.py`) | 700 líneas |
| Módulo de facturación y reportes (`tab_facturas.py`) | 691 líneas |
| Módulo financiero (`tab_finanzas.py`) | 491 líneas |
| Ventanas modales (`modals.py`) | 459 líneas |
| Controlador principal (`app.py`) | 431 líneas |
| Módulo exportador Excel (`exportador.py`) | 332 líneas |
| Componente de turnero (`tab_turnero.py`) | 288 líneas |
| Commits registrados en el repositorio Git | 46 commits |
| Tablas activas en SQLite | 9 tablas relacionales |
| Habilidades de ingeniería creadas (`.agents/skills/`) | 11 skills |
| Documentos de gobernanza y auditoría | 4 documentos en `docs/` |

### Requisitos
| Métrica | Valor |
| :--- | :---: |
| Requisitos Funcionales (RF) definidos | 23 |
| RF de Prioridad Alta | 19 |
| RF de Prioridad Media | 4 |
| Requisitos No Funcionales (RNF) definidos | 10 |
| RNF de Prioridad Alta | 7 |
| RNF de Prioridad Media | 3 |
| Cumplimiento de RF en código implementado | 100% (23 de 23 verificados) |

### Pruebas y Verificación
| Métrica | Valor |
| :--- | :---: |
| Módulos verificados con compilación estática (`py_compile`) | 10 de 10 (0 errores de sintaxis) |
| Diagnóstico de esquema de base de datos (`check_db.py`) | 100% de tablas y columnas validadas |
| Verificación de frontmatter y enlaces de skills | 11 de 11 validadas |
| Entorno de ejecución comprobado | Windows x64 con Python 3.14.0 |

### Entregables y Empaquetado
| Entregable | Dato / Dimensión |
| :--- | :---: |
| Ejecutable final para Windows (`dist/GestionMensajeria.exe`) | **32,1 MB** |
| Archivos de plantilla de especificación | `specs/templates/specs-template.md` |
| Registro histórico de especificaciones | `specs/changes/` |
| Formato de salida de reportes contables | Microsoft Excel (`.xlsx`) |

### Operación
| Métrica | Valor |
| :--- | :---: |
| Modo de operación | Local, autónomo y 100% Offline |
| Concurrencia de base de datos | Modo WAL con transacciones ACID |
| Ubicación de persistencia | `%APPDATA%\MensajeriaApp\mensajeria.db` |
| Esquema de seguridad | 3 niveles (Login, Operativa y por Pestaña) |
| Política de borrado de liquidaciones | Reversible (libera servicios al estado pendiente) |
