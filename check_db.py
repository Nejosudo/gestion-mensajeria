import sqlite3
import os
import platform

def _get_db_path() -> str:
    sistema = platform.system()
    if sistema == "Windows":
        base = os.environ.get("APPDATA", os.path.expanduser("~"))
    else:
        base = os.path.expanduser("~")
    directorio = os.path.join(base, "MensajeriaApp")
    return os.path.join(directorio, "mensajeria.db")

db_path = _get_db_path()
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("--- TABLA SERVICIOS ---")
cursor.execute("PRAGMA table_info(Servicios)")
for col in cursor.fetchall():
    print(col)

print("\n--- TABLA LIQUIDACIONES ---")
cursor.execute("PRAGMA table_info(Liquidaciones)")
for col in cursor.fetchall():
    print(col)

conn.close()
