import sqlite3, os
DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "settings.db"))

def connect():
    con = sqlite3.connect(DB_PATH, timeout=10)
    # safer early-phase concurrent reads
    try:
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("PRAGMA synchronous=NORMAL")
    except Exception:
        pass
    return con
