# Part 40: PART40-20260213-c506cdd0
import os, sqlite3, json

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "core_v2.db"))

DEFAULT_CONFIG = {
  "plans": {
    "free": {"price": 0, "invoice_limit": 10, "lead_limit": 25},
    "pro":  {"price": 1500, "invoice_limit": 100, "lead_limit": 500},
    "elite":{"price": 5000, "invoice_limit": 9999, "lead_limit": 99999}
  },
  "features": {
    "leadgen": True,
    "booking": True,
    "documents": True,
    "referrals": True,
    "payments": False
  }
}

def _connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def ensure_table():
    con = _connect()
    try:
        con.execute("""CREATE TABLE IF NOT EXISTS system_config (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )""")
        con.commit()
    finally:
        con.close()

def get_config() -> dict:
    ensure_table()
    con = _connect()
    try:
        row = con.execute("SELECT value FROM system_config WHERE key='main'").fetchone()
        if not row:
            con.execute("INSERT INTO system_config (key,value) VALUES (?,?)", ("main", json.dumps(DEFAULT_CONFIG)))
            con.commit()
            return DEFAULT_CONFIG
        try:
            return json.loads(row["value"])
        except Exception:
            return DEFAULT_CONFIG
    finally:
        con.close()

def save_config(cfg: dict) -> None:
    ensure_table()
    con = _connect()
    try:
        con.execute("REPLACE INTO system_config (key,value) VALUES (?,?)", ("main", json.dumps(cfg)))
        con.commit()
    finally:
        con.close()
