---
name: clientes-grupos-management
description: Gestión del catálogo de clientes corporativos y particulares, agrupación de clientes, registro histórico de servicios y filtrado dinámico por rangos de fecha en tab_clientes.
---

# Skill: Gestión de Clientes y Agrupaciones

## 1. Propósito y Alcance
Esta habilidad estandariza la gestión del directorio de clientes y sus relaciones dentro de `gestion-mensajeria`. Cubre las altas, bajas, modificaciones, búsqueda interactiva, visualización de volumen de pedidos y asignación de clientes a grupos o rutas.

## 2. Cuándo Usar Esta Skill
- Al modificar el comportamiento o la apariencia de la pestaña `TabClientes` (`ui/tabs/tab_clientes.py`).
- Al alterar las tablas `Clientes`, `GruposClientes` o `GrupoClienteRel` en `database/database.py`.
- Al ajustar la búsqueda con autocompletado de clientes al registrar nuevos servicios en `TabGestion`.
- Al implementar filtros temporales (Hoy, Esta Semana, Este Mes, Rango Personalizado) para clientes.

## 3. Modelo de Datos de Clientes
```sql
CREATE TABLE Clientes (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre         TEXT    NOT NULL UNIQUE,
    direccion      TEXT    DEFAULT '',
    telefono       TEXT    DEFAULT '',
    fecha_registro TEXT    NOT NULL
);

CREATE TABLE GruposClientes (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre         TEXT    NOT NULL UNIQUE
);

CREATE TABLE GrupoClienteRel (
    grupo_id       INTEGER NOT NULL,
    cliente_id     INTEGER NOT NULL,
    PRIMARY KEY (grupo_id, cliente_id),
    FOREIGN KEY (grupo_id) REFERENCES GruposClientes(id) ON DELETE CASCADE,
    FOREIGN KEY (cliente_id) REFERENCES Clientes(id) ON DELETE CASCADE
);
```

## 4. Flujo Operativo en `TabClientes`
1. **Buscador en Tiempo Real:** Entrada de texto con evento `<KeyRelease>` que filtra clientes por nombre o teléfono con debounce ágil para no saturar la UI.
2. **Filtros Temporales:** Radio buttons con tooltips para periodos:
   - `hoy`: Servicios del día actual (`strftime('%Y-%m-%d')`).
   - `semana`: Servicios registrados desde el inicio de la semana corriente.
   - `mes`: Servicios registrados en el mes en curso (`strftime('%Y-%m')`).
   - `todo`: Historial consolidado completo.
3. **Métricas por Cliente:** Cada tarjeta o fila muestra el número total de servicios contratados y el monto monetario asociado.
4. **Formulario Modal (`FormularioCliente` en `ui/modals.py`):** Diálogo para registrar o editar nombre, dirección y teléfono, garantizando la unicidad del nombre mediante validaciones antes de insertar.

## 5. Integración con Registro de Servicios (`TabGestion`)
- Al crear un servicio para un mensajero, el usuario puede teclear el nombre del cliente en un campo con sugerencias desplegables (`Listbox` en `CTkToplevel`).
- Si el cliente existe, se vincula `cliente_id` y `cliente_nombre`; si no existe, puede crearse al vuelo o asignarse como texto libre.

## 6. Criterios de Aceptación y Buenas Prácticas
- Respetar la restricción `UNIQUE` en el nombre de cliente; capturar `sqlite3.IntegrityError` y mostrar un mensaje claro con `CTkMessagebox` en caso de duplicados.
- Preservar la cascada en la relación de grupos (`ON DELETE CASCADE`) para evitar registros huérfanos.
