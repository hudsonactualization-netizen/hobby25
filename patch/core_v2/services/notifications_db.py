# Part 37 patch: PART37-20260213-ca8d99e1
import sqlite3, os, time, uuid
from typing import Any, Dict, List, Optional

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "core_v2.db"))

def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

def _connect(db_path: str = DB_PATH):
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    return con

def ensure_notification_tables(db_path: str = DB_PATH):
    con = _connect(db_path)
    try:
        con.execute("""CREATE TABLE IF NOT EXISTS notification_outbox (
            notif_id TEXT PRIMARY KEY,
            created_at_utc TEXT NOT NULL,
            created_by TEXT NOT NULL,
            channel TEXT NOT NULL,
            audience TEXT NOT NULL,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'queued',
            last_error TEXT
        )""")
        con.execute("CREATE INDEX IF NOT EXISTS idx_notif_status ON notification_outbox(status)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_notif_channel ON notification_outbox(channel)")
        con.commit()
    finally:
        con.close()

def add_notification(db_path: str, created_by: str, channel: str, audience: str, title: str, body: str) -> Dict[str, Any]:
    ensure_notification_tables(db_path)
    con = _connect(db_path)
    try:
        nid = uuid.uuid4().hex[:10]
        con.execute(
            "INSERT INTO notification_outbox (notif_id, created_at_utc, created_by, channel, audience, title, body, status, last_error) VALUES (?,?,?,?,?,?,?,?,?)",
            (nid, _now(), (created_by or "system").lower(), channel, audience, title, body, "queued", "")
        )
        con.commit()
        return {"notif_id": nid}
    finally:
        con.close()

def list_notifications(db_path: str, limit: int=200) -> List[Dict[str, Any]]:
    ensure_notification_tables(db_path)
    con = _connect(db_path)
    try:
        rows = con.execute(
            "SELECT * FROM notification_outbox ORDER BY created_at_utc DESC LIMIT ?",
            (int(limit),)
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        con.close()

def get_notification(db_path: str, notif_id: str) -> Optional[Dict[str, Any]]:
    ensure_notification_tables(db_path)
    con = _connect(db_path)
    try:
        r = con.execute("SELECT * FROM notification_outbox WHERE notif_id=?", (notif_id,)).fetchone()
        return dict(r) if r else None
    finally:
        con.close()

def mark_status(db_path: str, notif_id: str, status: str, last_error: str=""):
    con = _connect(db_path)
    try:
        con.execute("UPDATE notification_outbox SET status=?, last_error=? WHERE notif_id=?", (status, last_error, notif_id))
        con.commit()
    finally:
        con.close()
