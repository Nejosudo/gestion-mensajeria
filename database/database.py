import sqlite3
import os
import platform
import re
from datetime import datetime, timedelta

try:
    from zoneinfo import ZoneInfo
    COLOMBIA_TZ = ZoneInfo("America/Bogota")
except Exception:
    from datetime import timezone
    COLOMBIA_TZ = timezone(timedelta(hours=-5))


def get_now_colombia() -> datetime:
    """Retorna la fecha y hora actual en la zona horaria legal de Colombia (UTC-5)."""
    return datetime.now(COLOMBIA_TZ)

try:
    from dotenv import load_dotenv
    _ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    load_dotenv(os.path.join(_ROOT_DIR, ".env.local"), override=False)
    load_dotenv(os.path.join(_ROOT_DIR, ".env"), override=False)
except ImportError:
    pass

try:
    import psycopg2
    import psycopg2.extras
    DB_INTEGRITY_ERRORS = (sqlite3.IntegrityError, psycopg2.IntegrityError)
except ImportError:
    psycopg2 = None
    DB_INTEGRITY_ERRORS = (sqlite3.IntegrityError,)


def _get_database_url() -> str:
    url = os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL") or ""
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    return url


def _is_postgres() -> bool:
    return bool(_get_database_url() and psycopg2 is not None)


class _PgRow(dict):
    """Fila compatible con acceso por nombre ('col') y por índice numérico (0)."""
    def __getitem__(self, key):
        if isinstance(key, int):
            return list(self.values())[key]
        return super().__getitem__(key)


_INSERT_ID_TABLES = {
    "mensajeros", "servicios", "gastos", "liquidaciones",
    "clientes", "gruposclientes", "turnero",
}


class _PgCursor:
    """Wrapper de cursor psycopg2 compatible con sintaxis sqlite3 de este proyecto."""
    def __init__(self, cur):
        self._cur = cur
        self.lastrowid = None

    def execute(self, sql: str, params=None):
        pg_sql = sql.replace("?", "%s")
        pg_sql = re.sub(r"\bLIKE\b", "ILIKE", pg_sql, flags=re.IGNORECASE)
        stripped = pg_sql.lstrip()
        wants_id = False
        m = re.match(r"INSERT\s+INTO\s+([A-Za-z_][A-Za-z0-9_]*)", stripped, flags=re.IGNORECASE)
        if m and m.group(1).lower() in _INSERT_ID_TABLES and "RETURNING" not in stripped.upper():
            pg_sql = pg_sql.rstrip().rstrip(";") + " RETURNING id"
            wants_id = True

        self._cur.execute(pg_sql, params if params is not None else ())
        if wants_id:
            row = self._cur.fetchone()
            self.lastrowid = row["id"] if row else None
        return self

    def fetchone(self):
        row = self._cur.fetchone()
        return _PgRow(row) if row is not None else None

    def fetchall(self):
        return [_PgRow(r) for r in self._cur.fetchall()]

    def close(self):
        self._cur.close()


class _PgConn:
    """Wrapper de conexión psycopg2 compatible con sqlite3.Connection."""
    def __init__(self, conn):
        self._conn = conn

    def cursor(self):
        return _PgCursor(self._conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor))

    def execute(self, sql: str, params=None):
        cur = self.cursor()
        cur.execute(sql, params)
        return cur

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()

# ── Porcentaje Empresa ──
def get_porcentaje_empresa() -> float:
    """Obtiene el porcentaje de ganancia de la empresa."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT valor FROM Configuracion WHERE clave='porcentaje_empresa'")
    res = cursor.fetchone()
    conn.close()
    return float(res[0]) if res else 20.0

def set_porcentaje_empresa(valor: float):
    """Actualiza el porcentaje de ganancia de la empresa."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT valor FROM Configuracion WHERE clave='porcentaje_empresa'")
    if cursor.fetchone():
        cursor.execute("UPDATE Configuracion SET valor=? WHERE clave='porcentaje_empresa'", (str(valor),))
    else:
        cursor.execute("INSERT INTO Configuracion (clave, valor) VALUES ('porcentaje_empresa', ?)", (str(valor),))
    conn.commit()
    conn.close()

# ── Valor Aseo ──
def get_valor_aseo() -> float:
    """Obtiene el valor del aseo diario por mensajero."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT valor FROM Configuracion WHERE clave='valor_aseo'")
    res = cursor.fetchone()
    conn.close()
    return float(res[0]) if res else 1000.0

def set_valor_aseo(valor: float):
    """Actualiza el valor del aseo diario."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO Configuracion (clave, valor) VALUES ('valor_aseo', ?) "
        "ON CONFLICT (clave) DO UPDATE SET valor = EXCLUDED.valor",
        (str(valor),),
    )
    conn.commit()
    conn.close()


def _get_db_path() -> str:
    """Devuelve la ruta del archivo .db en el directorio Roaming del sistema."""
    sistema = platform.system()
    if sistema == "Windows":
        base = os.environ.get("APPDATA", os.path.expanduser("~"))
    elif sistema == "Darwin":
        base = os.path.join(os.path.expanduser("~"), "Library", "Application Support")
    else:  # Linux
        base = os.environ.get("XDG_DATA_HOME", os.path.join(os.path.expanduser("~"), ".local", "share"))

    return os.path.join(base, "MensajeriaApp", "mensajeria.db")


DB_PATH = _get_db_path()


def get_connection():
    """Crea y retorna una conexión a PostgreSQL (si DATABASE_URL está definida) o SQLite."""
    db_url = _get_database_url()
    if db_url:
        if psycopg2 is None:
            raise RuntimeError("psycopg2-binary es requerido cuando DATABASE_URL está configurada.")
        return _PgConn(psycopg2.connect(db_url))

    db_dir = os.path.dirname(DB_PATH)
    if db_dir:
        try:
            os.makedirs(db_dir, exist_ok=True)
        except OSError:
            fallback_dir = os.path.join("/tmp", "MensajeriaApp")
            os.makedirs(fallback_dir, exist_ok=True)
            conn = sqlite3.connect(os.path.join(fallback_dir, "mensajeria.db"))
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA foreign_keys=ON;")
            return conn

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def _init_db_postgres(conn):
    """Inicializa el esquema en PostgreSQL de forma idempotente."""
    cursor = conn.cursor()
    stmts = [
        """
        CREATE TABLE IF NOT EXISTS Mensajeros (
            id             SERIAL PRIMARY KEY,
            nombre         TEXT NOT NULL,
            telefono       TEXT NOT NULL,
            base_actual    DOUBLE PRECISION DEFAULT 0,
            identificativo INTEGER DEFAULT 0,
            estado_trabajo TEXT DEFAULT 'trabajando',
            dias_descanso  TEXT DEFAULT ''
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS Clientes (
            id             SERIAL PRIMARY KEY,
            nombre         TEXT NOT NULL UNIQUE,
            direccion      TEXT DEFAULT '',
            telefono       TEXT DEFAULT '',
            fecha_registro TEXT NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS Liquidaciones (
            id                 SERIAL PRIMARY KEY,
            mensajero_id       INTEGER REFERENCES Mensajeros(id) ON DELETE SET NULL,
            mensajero_nombre   TEXT,
            mensajero_telefono TEXT,
            fecha              TEXT NOT NULL,
            subtotal_servicios DOUBLE PRECISION NOT NULL,
            comision_empresa   DOUBLE PRECISION NOT NULL,
            descuento_aseo     DOUBLE PRECISION DEFAULT 0,
            base_prestada      DOUBLE PRECISION DEFAULT 0,
            total_bonos        DOUBLE PRECISION DEFAULT 0,
            neto_mensajero     DOUBLE PRECISION NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS Servicios (
            id             SERIAL PRIMARY KEY,
            mensajero_id   INTEGER NOT NULL REFERENCES Mensajeros(id) ON DELETE CASCADE,
            valor          DOUBLE PRECISION NOT NULL DEFAULT 5000,
            fecha          TEXT NOT NULL,
            descripcion    TEXT DEFAULT '',
            liquidacion_id INTEGER REFERENCES Liquidaciones(id) ON DELETE SET NULL,
            cliente_id     INTEGER REFERENCES Clientes(id) ON DELETE SET NULL,
            cliente_nombre TEXT,
            es_bono        INTEGER DEFAULT 0,
            valor_bono     DOUBLE PRECISION DEFAULT 0
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS Gastos (
            id          SERIAL PRIMARY KEY,
            descripcion TEXT NOT NULL,
            monto       DOUBLE PRECISION NOT NULL,
            fecha       TEXT NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS Turnero (
            id            SERIAL PRIMARY KEY,
            mensajero_id  INTEGER NOT NULL UNIQUE REFERENCES Mensajeros(id) ON DELETE CASCADE,
            fecha_entrada TEXT NOT NULL
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS Configuracion (
            clave TEXT PRIMARY KEY,
            valor TEXT
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS GruposClientes (
            id     SERIAL PRIMARY KEY,
            nombre TEXT NOT NULL UNIQUE
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS GrupoClienteRel (
            grupo_id   INTEGER REFERENCES GruposClientes(id) ON DELETE CASCADE,
            cliente_id INTEGER REFERENCES Clientes(id) ON DELETE CASCADE,
            PRIMARY KEY (grupo_id, cliente_id)
        );
        """,
    ]
    for stmt in stmts:
        cursor.execute(stmt)

    cursor.execute("SELECT valor FROM Configuracion WHERE clave='password_login'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO Configuracion (clave, valor) VALUES ('password_login', 'ya le llego')")
    cursor.execute("SELECT valor FROM Configuracion WHERE clave='password_operativa'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO Configuracion (clave, valor) VALUES ('password_operativa', 'ya le llego')")

    conn.commit()
    conn.close()


def init_db():
    """Crea las tablas si no existen."""
    conn = get_connection()
    if _is_postgres():
        _init_db_postgres(conn)
        return
    cursor = conn.cursor()

    # Primero: Crear las tablas base si no existen para evitar errores en las migraciones
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Mensajeros (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre      TEXT    NOT NULL,
            telefono    TEXT    NOT NULL,
            base_actual REAL    DEFAULT 0
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Servicios (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            mensajero_id    INTEGER,
            valor           REAL    NOT NULL DEFAULT 5000,
            fecha           TEXT    NOT NULL,
            descripcion     TEXT    DEFAULT '',
            liquidacion_id  INTEGER,
            FOREIGN KEY (mensajero_id) REFERENCES Mensajeros(id) ON DELETE SET NULL
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Liquidaciones (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            mensajero_id        INTEGER,
            mensajero_nombre    TEXT,
            mensajero_telefono  TEXT,
            fecha               TEXT    NOT NULL,
            subtotal_servicios  REAL    NOT NULL,
            comision_empresa    REAL    NOT NULL,
            descuento_aseo      REAL    NOT NULL DEFAULT 1000,
            base_prestada       REAL    NOT NULL DEFAULT 0,
            neto_mensajero      REAL    NOT NULL,
            FOREIGN KEY (mensajero_id) REFERENCES Mensajeros(id) ON DELETE SET NULL
        );
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Gastos (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            descripcion TEXT    NOT NULL,
            monto       REAL    NOT NULL,
            fecha       TEXT    NOT NULL
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Clientes (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre      TEXT    NOT NULL UNIQUE,
            direccion   TEXT    DEFAULT '',
            telefono    TEXT    DEFAULT '',
            fecha_registro TEXT NOT NULL
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Turnero (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            mensajero_id INTEGER UNIQUE NOT NULL,
            fecha_entrada TEXT NOT NULL,
            FOREIGN KEY (mensajero_id) REFERENCES Mensajeros(id) ON DELETE CASCADE
        );
    """)

    # --- Migración: Clientes columns ---
    try:
        cursor.execute("PRAGMA table_info(Clientes);")
        cols = [c[1] for c in cursor.fetchall()]
        if "fecha_registro" not in cols:
            cursor.execute("ALTER TABLE Clientes ADD COLUMN fecha_registro TEXT DEFAULT '';")
            conn.commit()
    except Exception as e:
        print("[Migración Clientes]", e)

    # --- Migración: Servicios ---
    cursor.execute("PRAGMA table_info(Servicios);")
    cols = [c[1] for c in cursor.fetchall()]
    for col, sql in [
        ("liquidacion_id", "ALTER TABLE Servicios ADD COLUMN liquidacion_id INTEGER NULL;"),
        ("cliente_id", "ALTER TABLE Servicios ADD COLUMN cliente_id INTEGER NULL;"),
        ("cliente_nombre", "ALTER TABLE Servicios ADD COLUMN cliente_nombre TEXT NULL;"),
        ("es_bono", "ALTER TABLE Servicios ADD COLUMN es_bono INTEGER DEFAULT 0;"),
        ("valor_bono", "ALTER TABLE Servicios ADD COLUMN valor_bono REAL DEFAULT 0;")
    ]:
        if col not in cols:
            try: cursor.execute(sql)
            except: pass

    # --- Migración: Liquidaciones ---
    cursor.execute("PRAGMA table_info(Liquidaciones);")
    cols = [c[1] for c in cursor.fetchall()]
    for col, sql in [
        ("base_prestada", "ALTER TABLE Liquidaciones ADD COLUMN base_prestada REAL DEFAULT 0;"),
        ("total_bonos", "ALTER TABLE Liquidaciones ADD COLUMN total_bonos REAL DEFAULT 0;")
    ]:
        if col not in cols:
            try: cursor.execute(sql)
            except: pass
    
    conn.commit()

    try:
        cursor.execute("PRAGMA table_info(Mensajeros);")
        cols = [c[1] for c in cursor.fetchall()]
        if "base_actual" not in cols:
            cursor.execute("ALTER TABLE Mensajeros ADD COLUMN base_actual REAL DEFAULT 0;")
        if "identificativo" not in cols:
            cursor.execute("ALTER TABLE Mensajeros ADD COLUMN identificativo INTEGER;")
        if "estado_trabajo" not in cols:
            cursor.execute("ALTER TABLE Mensajeros ADD COLUMN estado_trabajo TEXT DEFAULT 'trabajando';")
        if "dias_descanso" not in cols:
            cursor.execute("ALTER TABLE Mensajeros ADD COLUMN dias_descanso TEXT DEFAULT '';")
        conn.commit()
    except Exception as e:
        print("[Migración Mensajeros Cols]", e)

    # --- Migración: Si la tabla Servicios tiene columna 'estado' y no tiene 'descripcion', migrar datos ---
    try:
        cursor.execute("PRAGMA table_info(Servicios);")
        cols = [c[1] for c in cursor.fetchall()]
        if "estado" in cols and "descripcion" not in cols:
            # Renombrar tabla vieja
            cursor.execute("ALTER TABLE Servicios RENAME TO Servicios_old;")
            # Crear nueva tabla
            cursor.execute("""
                CREATE TABLE Servicios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    mensajero_id INTEGER NOT NULL,
                    valor REAL NOT NULL DEFAULT 5000,
                    fecha TEXT NOT NULL,
                    descripcion TEXT DEFAULT '',
                    FOREIGN KEY (mensajero_id) REFERENCES Mensajeros(id) ON DELETE CASCADE
                );
            """)
            # Copiar datos (sin estado)
            cursor.execute("INSERT INTO Servicios (id, mensajero_id, valor, fecha) SELECT id, mensajero_id, valor, fecha FROM Servicios_old;")
            cursor.execute("DROP TABLE Servicios_old;")
            conn.commit()
    except Exception as e:
        print("[Migración Servicios]", e)

    # --- Migración: Quitar ON DELETE CASCADE de Liquidaciones y Servicios ---
    try:
        cursor.execute("PRAGMA foreign_key_list(Liquidaciones);")
        fks = cursor.fetchall()
        # Si tiene ON DELETE CASCADE, recreamos la tabla
        has_cascade = any(fk["on_delete"] == "CASCADE" for fk in fks)
        
        # También checamos si faltan las nuevas columnas de nombre/teléfono
        cursor.execute("PRAGMA table_info(Liquidaciones);")
        cols = [c[1] for c in cursor.fetchall()]
        has_new_cols = "mensajero_nombre" in cols

        if has_cascade or not has_new_cols:
            print("[Migración] Reenlazando Liquidaciones para evitar borrado en cascada...")
            # 1. Renombrar vieja
            cursor.execute("ALTER TABLE Liquidaciones RENAME TO Liquidaciones_old;")
            # 2. Crear nueva (con la definición actualizada en init_db pero aquí repetida por seguridad)
            cursor.execute("""
                CREATE TABLE Liquidaciones (
                    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
                    mensajero_id        INTEGER,
                    mensajero_nombre    TEXT,
                    mensajero_telefono  TEXT,
                    fecha               TEXT    NOT NULL,
                    subtotal_servicios  REAL    NOT NULL,
                    comision_empresa    REAL    NOT NULL,
                    descuento_aseo      REAL    NOT NULL DEFAULT 1000,
                    base_prestada       REAL    NOT NULL DEFAULT 0,
                    neto_mensajero      REAL    NOT NULL,
                    FOREIGN KEY (mensajero_id) REFERENCES Mensajeros(id) ON DELETE SET NULL
                );
            """)
            # 3. Copiar datos e intentar traer nombres de Mensajeros si existen
            cursor.execute("""
                INSERT INTO Liquidaciones (
                    id, mensajero_id, fecha, subtotal_servicios, 
                    comision_empresa, descuento_aseo, base_prestada, neto_mensajero,
                    mensajero_nombre, mensajero_telefono
                )
                SELECT 
                    L.id, L.mensajero_id, L.fecha, L.subtotal_servicios, 
                    L.comision_empresa, L.descuento_aseo, L.base_prestada, L.neto_mensajero,
                    M.nombre, M.telefono
                FROM Liquidaciones_old L
                LEFT JOIN Mensajeros M ON L.mensajero_id = M.id;
            """)
            cursor.execute("DROP TABLE Liquidaciones_old;")
            conn.commit()

        # Lo mismo para Servicios
        cursor.execute("PRAGMA foreign_key_list(Servicios);")
        fks_s = cursor.fetchall()
        if any(fk["on_delete"] == "CASCADE" for fk in fks_s):
            print("[Migración] Reenlazando Servicios para evitar borrado en cascada...")
            cursor.execute("ALTER TABLE Servicios RENAME TO Servicios_old;")
            cursor.execute("""
                CREATE TABLE Servicios (
                    id              INTEGER PRIMARY KEY AUTOINCREMENT,
                    mensajero_id    INTEGER,
                    valor           REAL    NOT NULL DEFAULT 5000,
                    fecha           TEXT    NOT NULL,
                    descripcion     TEXT    DEFAULT '',
                    liquidacion_id  INTEGER,
                    FOREIGN KEY (mensajero_id) REFERENCES Mensajeros(id) ON DELETE SET NULL
                );
            """)
            cursor.execute("INSERT INTO Servicios SELECT * FROM Servicios_old;")
            cursor.execute("DROP TABLE Servicios_old;")
            conn.commit()

    except Exception as e:
        print("[Migración Cascade]", e)

    # --- Configuración del sistema ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Configuracion (
            clave TEXT PRIMARY KEY,
            valor TEXT
        );
    """)

    # Inicializar contraseñas por defecto si no existen
    cursor.execute("SELECT valor FROM Configuracion WHERE clave='password'")
    old_pass = cursor.fetchone()
    if old_pass:
        cursor.execute("INSERT OR REPLACE INTO Configuracion (clave, valor) VALUES ('password_login', ?)", (old_pass[0],))
        cursor.execute("INSERT OR REPLACE INTO Configuracion (clave, valor) VALUES ('password_operativa', ?)", (old_pass[0],))
        cursor.execute("DELETE FROM Configuracion WHERE clave='password'")
    else:
        cursor.execute("SELECT valor FROM Configuracion WHERE clave='password_login'")
        if not cursor.fetchone():
            cursor.execute("INSERT INTO Configuracion (clave, valor) VALUES ('password_login', 'ya le llego')")
        cursor.execute("SELECT valor FROM Configuracion WHERE clave='password_operativa'")
        if not cursor.fetchone():
            cursor.execute("INSERT INTO Configuracion (clave, valor) VALUES ('password_operativa', 'ya le llego')")

    # --- Grupos de Clientes ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS GruposClientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL UNIQUE
        );
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS GrupoClienteRel (
            grupo_id INTEGER,
            cliente_id INTEGER,
            PRIMARY KEY (grupo_id, cliente_id),
            FOREIGN KEY (grupo_id) REFERENCES GruposClientes(id) ON DELETE CASCADE,
            FOREIGN KEY (cliente_id) REFERENCES Clientes(id) ON DELETE CASCADE
        );
    """)

    conn.commit()
    conn.close()

# ── Password Management ──

def get_app_password(tipo: str = "login") -> str:
    """Retorna la contraseña solicitada (login, operativa o de pestañas)."""
    conn = get_connection()
    cursor = conn.cursor()
    # Mapeo de claves especiales
    if tipo == "login": clave = "password_login"
    elif tipo == "operativa": clave = "password_operativa"
    else: clave = tipo # Para claves de pestañas (tab_gestion, etc)
    
    cursor.execute("SELECT valor FROM Configuracion WHERE clave=?", (clave,))
    res = cursor.fetchone()
    conn.close()
    return res[0] if res else ""

def set_app_password(nueva_pass: str, tipo: str = "login"):
    """Actualiza la contraseña especificada."""
    conn = get_connection()
    if tipo == "login": clave = "password_login"
    elif tipo == "operativa": clave = "password_operativa"
    else: clave = tipo
    
    conn.execute(
        "INSERT INTO Configuracion (clave, valor) VALUES (?, ?) "
        "ON CONFLICT (clave) DO UPDATE SET valor = EXCLUDED.valor",
        (clave, nueva_pass),
    )
    conn.commit()
    conn.close()


# ── CRUD Mensajeros ─────────────────────────────────────────────────

def crear_mensajero(nombre: str, telefono: str, identificativo: int, estado_trabajo: str = 'trabajando', dias_descanso: str = '') -> int:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO Mensajeros (nombre, telefono, identificativo, estado_trabajo, dias_descanso) VALUES (?, ?, ?, ?, ?)", 
                   (nombre, telefono, identificativo, estado_trabajo, dias_descanso))
    conn.commit()
    nuevo_id = cursor.lastrowid
    conn.close()
    return nuevo_id if nuevo_id is not None else 0


def obtener_mensajeros(busqueda: str = "") -> list[dict]:
    conn = get_connection()
    query = """
        SELECT M.*, 
               (SELECT COUNT(*) FROM Servicios WHERE mensajero_id = M.id AND liquidacion_id IS NULL) as servicios_pendientes
        FROM Mensajeros M
    """
    params = []
    if busqueda:
        query += " WHERE M.nombre LIKE ? OR M.telefono LIKE ?"
        params = [f"%{busqueda}%", f"%{busqueda}%"]
    
    query += " ORDER BY M.nombre"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def actualizar_mensajero(id_: int, nombre: str, telefono: str, identificativo: int, estado_trabajo: str = 'trabajando', dias_descanso: str = ''):
    conn = get_connection()
    conn.execute("UPDATE Mensajeros SET nombre=?, telefono=?, identificativo=?, estado_trabajo=?, dias_descanso=? WHERE id=?", 
                 (nombre, telefono, identificativo, estado_trabajo, dias_descanso, id_))
    conn.commit()
    conn.close()


def eliminar_mensajero(id_: int):
    conn = get_connection()
    conn.execute("DELETE FROM Mensajeros WHERE id=?", (id_,))
    conn.commit()
    conn.close()


def actualizar_base_mensajero(id_: int, base: float):
    conn = get_connection()
    conn.execute("UPDATE Mensajeros SET base_actual=? WHERE id=?", (base, id_))
    conn.commit()
    conn.close()


# ── Servicios ────────────────────────────────────────────────────────

def crear_servicio(mensajero_id: int, valor: float = 5000, descripcion: str = "", cliente_id: int = None, cliente_nombre: str = None, es_bono: int = 0, valor_bono: float = 0) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    fecha = get_now_colombia().strftime("%Y-%m-%d %H:%M:%S")

    # Si no se pasó cliente_id pero sí cliente_nombre, intentar buscarlo
    if cliente_nombre and not cliente_id:
        c = cursor.execute("SELECT id FROM Clientes WHERE nombre = ?", (cliente_nombre.strip(),)).fetchone()
        if c: cliente_id = c[0]

    cursor.execute(
        "INSERT INTO Servicios (mensajero_id, valor, fecha, descripcion, cliente_id, cliente_nombre, es_bono, valor_bono) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (mensajero_id, valor, fecha, descripcion, cliente_id, cliente_nombre, es_bono, valor_bono)
    )
    conn.commit()
    nuevo_id = cursor.lastrowid
    conn.close()
    return nuevo_id if nuevo_id is not None else 0

def actualizar_servicio_completo(id_servicio: int, valor: float, descripcion: str, cliente_id: int = None, cliente_nombre: str = None, es_bono: int = 0, valor_bono: float = 0):
    conn = get_connection()
    cursor = conn.cursor()
    
    if cliente_nombre and not cliente_id:
        c = cursor.execute("SELECT id FROM Clientes WHERE nombre = ?", (cliente_nombre.strip(),)).fetchone()
        if c: cliente_id = c[0]

    cursor.execute(
        "UPDATE Servicios SET valor=?, descripcion=?, cliente_id=?, cliente_nombre=?, es_bono=?, valor_bono=? WHERE id=?", 
        (valor, descripcion, cliente_id, cliente_nombre, es_bono, valor_bono, id_servicio)
    )
    conn.commit()
    conn.close()


def obtener_servicios_pendientes(mensajero_id: int) -> list[dict]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM Servicios WHERE mensajero_id=? AND liquidacion_id IS NULL ORDER BY fecha DESC",
        (mensajero_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def obtener_servicios_del_dia(mensajero_id: int) -> list[dict]:
    """Obtiene solo los servicios PENDIENTES del día para el mensajero."""
    conn = get_connection()
    hoy = get_now_colombia().strftime("%Y-%m-%d")
    rows = conn.execute(
        "SELECT * FROM Servicios WHERE mensajero_id=? AND REPLACE(fecha, 'T', ' ') LIKE ? AND liquidacion_id IS NULL ORDER BY fecha DESC",
        (mensajero_id, f"{hoy}%")
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def actualizar_valor_servicio(id_servicio: int, nuevo_valor: float):
    conn = get_connection()
    conn.execute("UPDATE Servicios SET valor=? WHERE id=?", (nuevo_valor, id_servicio))
    conn.commit()
    conn.close()

def actualizar_descripcion_servicio(id_servicio: int, descripcion: str):
    conn = get_connection()
    conn.execute(
        "UPDATE Servicios SET descripcion=? WHERE id=?", 
        (descripcion, id_servicio)
    )
    conn.commit()
    conn.close()


def eliminar_servicio(id_servicio: int):
    conn = get_connection()
    conn.execute("DELETE FROM Servicios WHERE id=?", (id_servicio,))
    conn.commit()
    conn.close()


# ── Gastos ────────────────────────────────────────────────────────

def crear_gasto(descripcion: str, monto: float) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    fecha = get_now_colombia().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute(
        "INSERT INTO Gastos (descripcion, monto, fecha) VALUES (?, ?, ?)",
        (descripcion, monto, fecha)
    )
    conn.commit()
    nuevo_id = cursor.lastrowid
    conn.close()
    return nuevo_id if nuevo_id is not None else 0


def obtener_gastos(filtro: str = "todo") -> list[dict]:
    conn = get_connection()
    hoy = get_now_colombia()
    query = "SELECT * FROM Gastos"
    params = []

    if filtro == "hoy":
        query += " WHERE REPLACE(fecha, 'T', ' ') LIKE ?"
        params.append(f"{hoy.strftime('%Y-%m-%d')}%")
    elif filtro == "semana":
        inicio_semana = (hoy - timedelta(days=hoy.weekday())).strftime("%Y-%m-%d")
        query += " WHERE REPLACE(fecha, 'T', ' ') >= ?"
        params.append(inicio_semana)
    elif filtro == "mes":
        inicio_mes = hoy.strftime("%Y-%m-01")
        query += " WHERE REPLACE(fecha, 'T', ' ') >= ?"
        params.append(inicio_mes)
    elif "-" in filtro and len(filtro) == 10: # Formato YYYY-MM-DD
        query += " WHERE REPLACE(fecha, 'T', ' ') LIKE ?"
        params.append(f"{filtro}%")
    elif ".." in filtro: # Formato YYYY-MM-DD..YYYY-MM-DD
        inicio, fin = filtro.split("..")
        query += " WHERE REPLACE(fecha, 'T', ' ') >= ? AND REPLACE(fecha, 'T', ' ') <= ?"
        params.append(f"{inicio} 00:00:00")
        params.append(f"{fin} 23:59:59")

    query += " ORDER BY fecha DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def eliminar_gasto(id_gasto: int):
    conn = get_connection()
    conn.execute("DELETE FROM Gastos WHERE id=?", (id_gasto,))
    conn.commit()
    conn.close()



# ── Liquidaciones ─────

def eliminar_liquidacion(id_liquidacion: int):
    """
    Elimina una liquidación de la base de datos.
    Los servicios asociados conservan su liquidacion_id (no vuelven a quedar pendientes)
    pero al no existir ya el registro en la tabla Liquidaciones, ya no se contabilizan
    en los informes financieros.
    """
    conn = get_connection()
    cursor = conn.cursor()
    # Ya no se resetean los servicios a NULL
    cursor.execute("DELETE FROM Liquidaciones WHERE id = ?", (id_liquidacion,))
    conn.commit()
    conn.close()

def obtener_servicios_por_liquidacion(id_liquidacion: int) -> list[dict]:
    """Obtiene los servicios asociados a una liquidación específica."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM Servicios WHERE liquidacion_id=? ORDER BY fecha",
        (id_liquidacion,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def ejecutar_liquidacion(mensajero_id: int, base: float = 0, pendientes: list | None = None) -> dict | None:
    """
    Agrupa servicios pendientes, descuenta base y registra la liquidación.
    """
    if pendientes is None:
        pendientes = obtener_servicios_pendientes(mensajero_id)
        
    if not pendientes:
        return None

    # Lógica de conteo: Solo cuenta si valor_servicio > 0
    # Los "Ajustes de Bono" (valor=0) no cuentan como servicio
    num_servicios = len([s for s in pendientes if s["valor"] > 0])
    # Se permite liquidar aunque num_servicios sea 0 (solo bonos/ajustes)
    if not pendientes:
        return None

    subtotal = sum(s["valor"] for s in pendientes)
    porcentaje = get_porcentaje_empresa() / 100.0
    comision = subtotal * porcentaje
    # El neto es la ganancia por el trabajo (resto)
    neto = subtotal - comision
    fecha = get_now_colombia().strftime("%Y-%m-%d %H:%M:%S")

    conn = get_connection()
    cursor = conn.cursor()

    # Obtener datos actuales del mensajero para persistencia
    mensajero = conn.execute("SELECT nombre, telefono FROM Mensajeros WHERE id=?", (mensajero_id,)).fetchone()
    m_nombre = mensajero["nombre"] if mensajero else "Mensajero Eliminado"
    m_telefono = mensajero["telefono"] if mensajero else ""

    # Registrar liquidación (la base se guarda por separado)
    # Aseo: Valor dinámico por cada día único que contenga servicios
    val_aseo_unit = get_valor_aseo()
    
    dias_unicos = set(s["fecha"].split(" ")[0] for s in pendientes)
    aseo = len(dias_unicos) * val_aseo_unit
    
    # Calcular bonos usando la nueva columna valor_bono
    total_bonos = sum(s.get("valor_bono", 0) for s in pendientes)
    
    # El neto es el subtotal menos la comisión y el aseo, más los bonos
    # (El subtotal son solo los servicios, los bonos se suman aparte al mensajero)
    neto = subtotal - comision - aseo + total_bonos
    
    cursor.execute("""
        INSERT INTO Liquidaciones (mensajero_id, mensajero_nombre, mensajero_telefono, fecha,
                                   subtotal_servicios, comision_empresa, descuento_aseo,
                                   base_prestada, total_bonos, neto_mensajero)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (mensajero_id, m_nombre, m_telefono, fecha, subtotal, comision, aseo, base, total_bonos, neto))
    liq_id = cursor.lastrowid

    # Asignar liquidacion_id a los servicios liquidados
    ids_servicios = [s["id"] for s in pendientes]
    placeholders = ",".join("?" * len(ids_servicios))
    cursor.execute(
        f"UPDATE Servicios SET liquidacion_id=? WHERE id IN ({placeholders})",
        (liq_id, *ids_servicios)
    )

    conn.commit()
    conn.close()

    return {
        "id": liq_id,
        "mensajero": m_nombre,
        "cantidad_servicios": len(pendientes),
        "subtotal": subtotal,
        "comision": comision,
        "descuento_aseo": aseo,
        "total_bonos": total_bonos,
        "neto": neto,
        "fecha": fecha,
    }


def obtener_liquidaciones(filtro: str = "todo") -> list[dict]:
    """
    Devuelve liquidaciones filtradas. filtro: 'hoy', 'semana', 'mes', 'todo'.
    Ademas incluye el total de servicios como num_servicios.
    """
    conn = get_connection()
    hoy = get_now_colombia()

    query_base = """
        SELECT L.*, 
               COALESCE(L.mensajero_nombre, M.nombre) AS mensajero_nombre, 
               COALESCE(L.mensajero_telefono, M.telefono) AS mensajero_telefono,
               (SELECT COUNT(*) FROM Servicios WHERE liquidacion_id = L.id AND valor > 0) AS num_servicios
        FROM Liquidaciones L
        LEFT JOIN Mensajeros M ON L.mensajero_id = M.id
    """

    if filtro == "hoy":
        fecha_inicio = hoy.strftime("%Y-%m-%d")
        query = query_base + " WHERE REPLACE(L.fecha, 'T', ' ') LIKE ? ORDER BY L.fecha DESC"
        rows = conn.execute(query, (f"{fecha_inicio}%",)).fetchall()
    elif filtro == "semana":
        inicio_semana = (hoy - timedelta(days=hoy.weekday())).strftime("%Y-%m-%d")
        query = query_base + " WHERE REPLACE(L.fecha, 'T', ' ') >= ? ORDER BY L.fecha DESC"
        rows = conn.execute(query, (inicio_semana,)).fetchall()
    elif filtro == "mes":
        inicio_mes = hoy.strftime("%Y-%m-01")
        query = query_base + " WHERE REPLACE(L.fecha, 'T', ' ') >= ? ORDER BY L.fecha DESC"
        rows = conn.execute(query, (inicio_mes,)).fetchall()
    elif "-" in filtro and len(filtro) == 10: # Formato YYYY-MM-DD
        query = query_base + " WHERE REPLACE(L.fecha, 'T', ' ') LIKE ? ORDER BY L.fecha DESC"
        rows = conn.execute(query, (f"{filtro}%",)).fetchall()
    elif ".." in filtro: # Formato YYYY-MM-DD..YYYY-MM-DD
        inicio, fin = filtro.split("..")
        query = query_base + " WHERE REPLACE(L.fecha, 'T', ' ') >= ? AND REPLACE(L.fecha, 'T', ' ') <= ? ORDER BY L.fecha DESC"
        rows = conn.execute(query, (f"{inicio} 00:00:00", f"{fin} 23:59:59")).fetchall()
    else:
        query = query_base + " ORDER BY L.fecha DESC"
        rows = conn.execute(query).fetchall()

    conn.close()
    return [dict(row) for row in rows]
# ── Clientes ────────────────────────────────────────────────────────

def crear_cliente(nombre: str, direccion: str = "", telefono: str = "") -> int:
    conn = get_connection()
    cursor = conn.cursor()
    fecha = get_now_colombia().strftime("%Y-%m-%d %H:%M:%S")
    try:
        cursor.execute(
            "INSERT INTO Clientes (nombre, direccion, telefono, fecha_registro) VALUES (?, ?, ?, ?)",
            (nombre, direccion, telefono, fecha)
        )
        conn.commit()
        nuevo_id = cursor.lastrowid
    except DB_INTEGRITY_ERRORS:
        nuevo_id = 0
    conn.close()
    return nuevo_id if nuevo_id is not None else 0

def obtener_clientes(busqueda: str = "", filtro: str = "todo") -> list[dict]:
    conn = get_connection()
    hoy = get_now_colombia()
    
    # Construir la condición de fecha para las subconsultas
    fecha_cond = ""
    f_params = []
    
    if filtro == "hoy":
        fecha_cond = " AND REPLACE(fecha, 'T', ' ') LIKE ?"
        f_params.append(f"{hoy.strftime('%Y-%m-%d')}%")
    elif filtro == "semana":
        inicio_semana = (hoy - timedelta(days=hoy.weekday())).strftime("%Y-%m-%d")
        fecha_cond = " AND REPLACE(fecha, 'T', ' ') >= ?"
        f_params.append(inicio_semana)
    elif filtro == "mes":
        inicio_mes = hoy.strftime("%Y-%m-01")
        fecha_cond = " AND REPLACE(fecha, 'T', ' ') >= ?"
        f_params.append(inicio_mes)
    elif "-" in filtro and len(filtro) == 10: # YYYY-MM-DD
        fecha_cond = " AND REPLACE(fecha, 'T', ' ') LIKE ?"
        f_params.append(f"{filtro}%")
    elif ".." in filtro: # YYYY-MM-DD..YYYY-MM-DD
        inicio, fin = filtro.split("..")
        fecha_cond = " AND REPLACE(fecha, 'T', ' ') >= ? AND REPLACE(fecha, 'T', ' ') <= ?"
        f_params.append(f"{inicio} 00:00:00")
        f_params.append(f"{fin} 23:59:59")

    query = f"""
        SELECT C.*, 
               (SELECT COUNT(*) FROM Servicios WHERE (cliente_id = C.id OR cliente_nombre = C.nombre) {fecha_cond}) as total_servicios,
               (SELECT MAX(fecha) FROM Servicios WHERE (cliente_id = C.id OR cliente_nombre = C.nombre) {fecha_cond}) as ultima_fecha
        FROM Clientes C
    """
    
    params = []
    # Usar los parámetros de fecha en ambas subconsultas (total_servicios y ultima_fecha)
    # Sin embargo, como están en el SELECT, debemos duplicar f_params para cada subconsulta
    full_params = f_params + f_params
    
    if busqueda:
        query += " WHERE C.nombre LIKE ? OR C.direccion LIKE ? OR C.telefono LIKE ?"
        full_params += [f"%{busqueda}%", f"%{busqueda}%", f"%{busqueda}%"]
    
    query += " ORDER BY C.nombre"
    rows = conn.execute(query, full_params).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def actualizar_cliente(id_: int, nombre: str, direccion: str, telefono: str):
    conn = get_connection()
    conn.execute("UPDATE Clientes SET nombre=?, direccion=?, telefono=? WHERE id=?", (nombre, direccion, telefono, id_))
    conn.commit()
    conn.close()

def eliminar_cliente(id_: int):
    conn = get_connection()
    conn.execute("DELETE FROM Clientes WHERE id=?", (id_,))
    conn.commit()
    conn.close()

def sugerir_clientes(busqueda: str) -> list[str]:
    """Retorna una lista de nombres de clientes que coincidan con el inicio de la búsqueda."""
    if not busqueda: return []
    conn = get_connection()
    rows = conn.execute(
        "SELECT nombre FROM Clientes WHERE nombre LIKE ? LIMIT 5",
        (f"{busqueda}%",)
    ).fetchall()
    conn.close()
    return [r["nombre"] for r in rows]


# ── Turnero ─────────────────────────────────────────────────────────

def registrar_en_turno(mensajero_id: int):
    """Agrega un mensajero al final de la cola del turnero."""
    conn = get_connection()
    fecha = get_now_colombia().strftime("%Y-%m-%d %H:%M:%S")
    try:
        conn.execute(
            "INSERT INTO Turnero (mensajero_id, fecha_entrada) VALUES (?, ?)",
            (mensajero_id, fecha)
        )
        conn.commit()
    except DB_INTEGRITY_ERRORS:
        # Ya está en turno, actualizar fecha para mover al final si se desea, 
        # o simplemente ignorar. Aquí lo ignoramos porque el usuario dice "se van registrando".
        pass
    conn.close()

def obtener_cola_turnos() -> list[dict]:
    """Obtiene la lista de mensajeros en el turnero ordenados por llegada."""
    conn = get_connection()
    query = """
        SELECT T.*, M.nombre, M.telefono
        FROM Turnero T
        JOIN Mensajeros M ON T.mensajero_id = M.id
        ORDER BY T.fecha_entrada ASC
    """
    rows = conn.execute(query).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def quitar_de_turno(mensajero_id: int):
    """Elimina un mensajero de la cola."""
    conn = get_connection()
    conn.execute("DELETE FROM Turnero WHERE mensajero_id = ?", (mensajero_id,))
    conn.commit()
    conn.close()

def avanzar_turno(mensajero_id: int):
    """Mueve al mensajero al final de la cola (actualiza su fecha de entrada)."""
    conn = get_connection()
    fecha = get_now_colombia().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute(
        "UPDATE Turnero SET fecha_entrada = ? WHERE mensajero_id = ?",
        (fecha, mensajero_id)
    )
    conn.commit()
    conn.close()

def obtener_siguiente_en_turno() -> dict | None:
    """Retorna el primer mensajero en la cola."""
    conn = get_connection()
    query = """
        SELECT T.*, M.nombre, M.telefono
        FROM Turnero T
        JOIN Mensajeros M ON T.mensajero_id = M.id
        ORDER BY T.fecha_entrada ASC
        LIMIT 1
    """
    row = conn.execute(query).fetchone()
    conn.close()
    return dict(row) if row else None

def limpiar_turnero():
    """Vacía toda la cola."""
    conn = get_connection()
    conn.execute("DELETE FROM Turnero")
    conn.commit()
    conn.close()

# ── Grupos de Clientes ─────────────────────────────────────────────────────────

def crear_grupo_clientes(nombre: str) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO GruposClientes (nombre) VALUES (?)", (nombre,))
        conn.commit()
        nuevo_id = cursor.lastrowid
    except DB_INTEGRITY_ERRORS:
        nuevo_id = 0
    conn.close()
    return nuevo_id if nuevo_id is not None else 0

def obtener_grupos_clientes() -> list[dict]:
    conn = get_connection()
    rows = conn.execute("SELECT * FROM GruposClientes ORDER BY nombre").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def eliminar_grupo_clientes(grupo_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM GruposClientes WHERE id=?", (grupo_id,))
    conn.commit()
    conn.close()

def agregar_cliente_a_grupo(grupo_id: int, cliente_id: int):
    conn = get_connection()
    try:
        conn.execute("INSERT INTO GrupoClienteRel (grupo_id, cliente_id) VALUES (?, ?)", (grupo_id, cliente_id))
        conn.commit()
    except DB_INTEGRITY_ERRORS:
        pass
    conn.close()

def remover_cliente_de_grupo(grupo_id: int, cliente_id: int):
    conn = get_connection()
    conn.execute("DELETE FROM GrupoClienteRel WHERE grupo_id=? AND cliente_id=?", (grupo_id, cliente_id))
    conn.commit()
    conn.close()

def obtener_clientes_por_grupo(grupo_id: int) -> list[dict]:
    conn = get_connection()
    query = """
        SELECT C.*, 
               (SELECT COUNT(*) FROM Servicios WHERE (cliente_id = C.id OR cliente_nombre = C.nombre)) as total_servicios,
               (SELECT MAX(fecha) FROM Servicios WHERE (cliente_id = C.id OR cliente_nombre = C.nombre)) as ultima_fecha
        FROM Clientes C
        JOIN GrupoClienteRel GCR ON C.id = GCR.cliente_id
        WHERE GCR.grupo_id = ?
        ORDER BY C.nombre
    """
    rows = conn.execute(query, (grupo_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]
