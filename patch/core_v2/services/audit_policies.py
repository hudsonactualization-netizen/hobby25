import sqlite3, os, json, datetime

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "settings.db"))

def _now():
    return datetime.datetime.utcnow().isoformat() + "Z"

def ensure_tables():
    con = sqlite3.connect(DB_PATH)
    con.execute('''CREATE TABLE IF NOT EXISTS audit_plus(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts_utc TEXT NOT NULL,
        actor TEXT NOT NULL,
        action TEXT NOT NULL,
        target TEXT NOT NULL,
        meta_json TEXT NOT NULL
    )''')
    con.execute('''CREATE TABLE IF NOT EXISTS policies(
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL
    )''')
    # defaults
    defaults = {
        "allow_exports":"1",
        "allow_public_links":"1",
        "maintenance_window_start":"02:00",
        "maintenance_window_end":"04:00"
    }
    for k,v in defaults.items():
        r = con.execute("SELECT key FROM policies WHERE key=?", (k,)).fetchone()
        if not r:
            con.execute("INSERT INTO policies(key,value) VALUES(?,?)", (k,v))
    con.commit()
    con.close()

def log_event(actor:str, action:str, target:str, meta:dict=None):
    ensure_tables()
    meta = meta or {}
    con = sqlite3.connect(DB_PATH)
    con.execute("INSERT INTO audit_plus(ts_utc,actor,action,target,meta_json) VALUES(?,?,?,?,?)",
                (_now(), actor, action, target, json.dumps(meta)))
    con.commit()
    con.close()

def get_events(limit=100):
    ensure_tables()
    con = sqlite3.connect(DB_PATH)
    rows = con.execute("SELECT ts_utc,actor,action,target,meta_json FROM audit_plus ORDER BY id DESC LIMIT ?",
                       (int(limit),)).fetchall()
    con.close()
    out=[]
    for r in rows:
        out.append({"ts_utc":r[0],"actor":r[1],"action":r[2],"target":r[3],"meta":json.loads(r[4] or "{}")})
    return out

def get_policies():
    ensure_tables()
    con = sqlite3.connect(DB_PATH)
    rows = con.execute("SELECT key,value FROM policies").fetchall()
    con.close()
    return {k:v for k,v in rows}

def set_policy(key, value):
    ensure_tables()
    con = sqlite3.connect(DB_PATH)
    con.execute("INSERT OR REPLACE INTO policies(key,value) VALUES(?,?)", (key, str(value)))
    con.commit()
    con.close()
