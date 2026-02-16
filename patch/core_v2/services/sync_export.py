import sqlite3, os, json, datetime, zipfile, io
from .db import connect

def _now():
    return datetime.datetime.utcnow().isoformat() + "Z"

def ensure_tables():
    con = connect()
    con.execute('''CREATE TABLE IF NOT EXISTS sync_queue(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts_utc TEXT NOT NULL,
        kind TEXT NOT NULL,
        payload_json TEXT NOT NULL,
        status TEXT NOT NULL
    )''')
    con.commit()
    con.close()

def enqueue(kind:str, payload:dict):
    ensure_tables()
    con = connect()
    con.execute("INSERT INTO sync_queue(ts_utc,kind,payload_json,status) VALUES(?,?,?,?)",
                (_now(), kind, json.dumps(payload), "queued"))
    con.commit()
    con.close()

def list_items(limit=200):
    ensure_tables()
    con = connect()
    rows = con.execute("SELECT id,ts_utc,kind,payload_json,status FROM sync_queue ORDER BY id DESC LIMIT ?",
                       (int(limit),)).fetchall()
    con.close()
    out=[]
    for r in rows:
        out.append({"id":r[0],"ts_utc":r[1],"kind":r[2],"payload":json.loads(r[3] or "{}"),"status":r[4]})
    return out

def build_export_zip(root_dir:str):
    # root_dir should be app/core_v2 root
    buf = io.BytesIO()
    z = zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED)

    # include settings
    for rel in ["data/settings.json", "data/settings.db"]:
        path = os.path.join(root_dir, rel)
        if os.path.exists(path):
            z.write(path, arcname=rel)

    # include invoices PDFs if any (best-effort: some engines generate on demand)
    inv_dir = os.path.join(root_dir, "data", "exports")
    if os.path.isdir(inv_dir):
        for fn in os.listdir(inv_dir):
            if fn.lower().endswith(".pdf") or fn.lower().endswith(".csv") or fn.lower().endswith(".json"):
                z.write(os.path.join(inv_dir, fn), arcname=os.path.join("data/exports", fn))

    z.close()
    buf.seek(0)
    return buf.getvalue()
