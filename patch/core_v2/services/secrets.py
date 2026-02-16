import sqlite3, os
from .encryption import encrypt, decrypt

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "settings.db"))

def ensure_table():
    con = sqlite3.connect(DB_PATH)
    con.execute('''CREATE TABLE IF NOT EXISTS secrets(
        key TEXT PRIMARY KEY,
        value_enc TEXT NOT NULL
    )''')
    con.commit()
    con.close()

def set_secret(key, value):
    ensure_table()
    con = sqlite3.connect(DB_PATH)
    con.execute("INSERT OR REPLACE INTO secrets(key,value_enc) VALUES(?,?)",
                (key, encrypt(value)))
    con.commit()
    con.close()

def get_secret(key):
    ensure_table()
    con = sqlite3.connect(DB_PATH)
    r = con.execute("SELECT value_enc FROM secrets WHERE key=?", (key,)).fetchone()
    con.close()
    if not r:
        return None
    return decrypt(r[0])

def list_secrets():
    ensure_table()
    con = sqlite3.connect(DB_PATH)
    rows = con.execute("SELECT key FROM secrets").fetchall()
    con.close()
    return [r[0] for r in rows]
