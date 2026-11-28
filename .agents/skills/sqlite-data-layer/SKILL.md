---
name: sqlite-data-layer
description: Manejo seguro y óptimo de la base de datos SQLite local, ciclo de vida de conexiones, modo WAL, integridad referencial con foreign keys, migraciones automáticas y consultas transaccionales.
---

# Skill: Capa de Acceso a Datos SQLite (SQLite Data Layer)

## 1. Propósito y Alcance
Esta habilidad rige todas las operaciones sobre el motor SQLite integrado en `gestion-mensajeria`. Establece los estándares para escribir consultas seguras, gestionar transacciones, aplicar migraciones progresivas no destructivas y preservar la integridad de los datos en el equipo del cliente.

## 2. Cuándo Usar Esta Skill
- Al añadir o modificar tablas, columnas, índices o restricciones en la base de datos.
- Al escribir o ajustar consultas en `database/database.py`.
- Al realizar tareas de mantenimiento, optimización o diagnóstico de la base de datos (por ejemplo, `check_db.py`).
- Al resolver problemas de bloqueos de archivo (`database is locked`) o problemas de transacciones concurrentes.

## 3. Ubicación y Conexión de la Base de Datos
- **Ruta del archivo:** Se resuelve dinámicamente según el sistema operativo mediante la función `_get_db_path()`:
  - En Windows: `%APPDATA%\MensajeriaApp\mensajeria.db`
  - En macOS: `~/Library/Application Support/MensajeriaApp/mensajeria.db`
  - En Linux: `~/.local/share/MensajeriaApp/mensajeria.db`
- **Configuración de Conexión:**
  ```python
  def get_connection() -> sqlite3.Connection:
      conn = sqlite3.connect(DB_PATH)
      conn.row_factory = sqlite3.Row
      conn.execute("PRAGMA journal_mode=WAL;")
      conn.execute("PRAGMA foreign_keys=ON;")
      return conn
  ```
- **Modo WAL (Write-Ahead Logging):** Permite lecturas concurrentes sin bloquear escrituras.
- **Foreign Keys Activadas:** Es obligatorio ejecutar `PRAGMA foreign_keys=ON;` en cada nueva conexión.

## 4. Estándar de Migraciones Progresivas (`init_db()`)
El proyecto no utiliza un ORM pesado ni herramientas de migración externas (como Alembic). Todas las migraciones se gestionan de manera idempotente dentro de la función `init_db()` en `database/database.py`:
1. Primero se ejecutan las sentencias `CREATE TABLE IF NOT EXISTS` para todas las tablas base.
2. Luego, para cada nueva columna introducida con el tiempo, se inspecciona `PRAGMA table_info(nombre_tabla);` antes de alterar la estructura:
   ```python
   cursor.execute("PRAGMA table_info(Servicios);")
   cols = [c[1] for c in cursor.fetchall()]
   if "es_bono" not in cols:
       cursor.execute("ALTER TABLE Servicios ADD COLUMN es_bono INTEGER DEFAULT 0;")
   ```
3. Toda nueva columna debe tener un valor por defecto seguro (`DEFAULT`) para evitar errores en registros previos.

## 5. Reglas de Transacciones y Cierre de Conexiones
- Cada función que interactúe con la base de datos debe obtener su propia conexión con `conn = get_connection()` y cerrarla obligatoriamente en un bloque seguro (`conn.close()`).
- Para operaciones compuestas (como `liquidar_mensajero`), utilizar transacciones atómicas con `conn.commit()` explícito al finalizar, o revertir en caso de excepción con `conn.rollback()`.
- Usar siempre consultas parametrizadas con placeholders `?` para prevenir inyecciones SQL y formatear tipos de forma confiable.

## 6. Verificaciones de Calidad y Criterios de Aceptación
- No realizar migraciones destructivas (`DROP TABLE` o eliminación de columnas en producción sin plan de contingencia).
- Verificar que el script `check_db.py` o consultas de introspección confirmen las tablas esperadas tras cualquier cambio de esquema.
