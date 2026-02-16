import sqlite3, datetime
from typing import Optional, Dict, Any

def utc_now_z():
    return datetime.datetime.utcnow().isoformat() + "Z"

def ensure_publish_table(con: sqlite3.Connection):
    con.execute("""CREATE TABLE IF NOT EXISTS publish_jobs (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      created_at_utc TEXT NOT NULL,
      updated_at_utc TEXT NOT NULL,
      created_by TEXT NOT NULL,
      client_token TEXT,
      business_name TEXT,
      site_slug TEXT NOT NULL,
      source_path TEXT NOT NULL,
      target TEXT NOT NULL,
      custom_domain TEXT,
      status TEXT NOT NULL,
      status_detail TEXT,
      last_error TEXT
    );""")
    con.execute("CREATE INDEX IF NOT EXISTS idx_publish_jobs_slug ON publish_jobs(site_slug);")
    con.execute("CREATE INDEX IF NOT EXISTS idx_publish_jobs_token ON publish_jobs(client_token);")
    con.execute("CREATE INDEX IF NOT EXISTS idx_publish_jobs_status ON publish_jobs(status);")
    con.commit()

def create_job(con: sqlite3.Connection, created_by: str, site_slug: str, source_path: str,
               target: str="subdomain", client_token: Optional[str]=None,
               business_name: str="", custom_domain: str="") -> int:
    ensure_publish_table(con)
    now = utc_now_z()
    cur = con.execute(
        "INSERT INTO publish_jobs (created_at_utc,updated_at_utc,created_by,client_token,business_name,site_slug,source_path,target,custom_domain,status,status_detail,last_error) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
        (now, now, created_by, client_token, business_name, site_slug, source_path, target, custom_domain, "queued",
         "Queued for publishing.", "")
    )
    con.commit()
    return int(cur.lastrowid)

def update_status(con: sqlite3.Connection, job_id: int, status: str, detail: str="", last_error: str=""):
    ensure_publish_table(con)
    now = utc_now_z()
    con.execute(
        "UPDATE publish_jobs SET updated_at_utc=?, status=?, status_detail=?, last_error=? WHERE id=?",
        (now, status, detail, last_error, job_id)
    )
    con.commit()

def get_job(con: sqlite3.Connection, job_id: int) -> Optional[Dict[str, Any]]:
    con.row_factory = sqlite3.Row
    ensure_publish_table(con)
    row = con.execute("SELECT * FROM publish_jobs WHERE id=?", (job_id,)).fetchone()
    return dict(row) if row else None

def list_jobs(con: sqlite3.Connection, limit: int=50, status: str=""):
    con.row_factory = sqlite3.Row
    ensure_publish_table(con)
    if status:
        rows = con.execute("SELECT * FROM publish_jobs WHERE status=? ORDER BY id DESC LIMIT ?", (status, limit)).fetchall()
    else:
        rows = con.execute("SELECT * FROM publish_jobs ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [dict(r) for r in rows]

def list_jobs_for_client(con: sqlite3.Connection, client_token: str, limit: int=25):
    con.row_factory = sqlite3.Row
    ensure_publish_table(con)
    rows = con.execute(
        "SELECT * FROM publish_jobs WHERE client_token=? ORDER BY id DESC LIMIT ?",
        (client_token, limit)
    ).fetchall()
    return [dict(r) for r in rows]
