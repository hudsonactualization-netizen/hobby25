# Part 56 site forms service — PART56-20260213-90d39f9e
from __future__ import annotations
import os, sqlite3, json, hashlib
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional, Tuple

try:
    from . import db as dbs
    DB_PATH = dbs.DB_PATH
except Exception:
    DB_PATH = os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "settings.db"))
DB_PATH = os.path.abspath(DB_PATH)

def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00","Z")

def _con():
    return sqlite3.connect(DB_PATH)

def ensure_tables():
    con = _con()
    try:
        con.execute('''CREATE TABLE IF NOT EXISTS site_form_submissions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at_utc TEXT NOT NULL,
            updated_at_utc TEXT NOT NULL,
            site_slug TEXT NOT NULL,
            form_type TEXT NOT NULL,
            name TEXT,
            phone TEXT,
            email TEXT,
            message TEXT,
            payload_json TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'new',
            status_note TEXT
        )''')
        con.execute('''CREATE TABLE IF NOT EXISTS site_form_rate(
            key TEXT PRIMARY KEY,
            window_start_utc TEXT NOT NULL,
            count INTEGER NOT NULL
        )''')
        con.commit()
    finally:
        con.close()

def _hash_key(ip: str, site_slug: str, form_type: str) -> str:
    s = f"{ip}|{site_slug}|{form_type}"
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def allow(ip: str, site_slug: str, form_type: str, limit: int=15, window_seconds: int=3600) -> Tuple[bool,str]:
    """Simple abuse throttle: per (ip, site_slug, form_type)."""
    ensure_tables()
    k = _hash_key(ip or "", site_slug or "", form_type or "")
    con = _con()
    try:
        row = con.execute("SELECT window_start_utc, count FROM site_form_rate WHERE key=?", (k,)).fetchone()
        now = datetime.now(timezone.utc)
        if not row:
            con.execute("INSERT INTO site_form_rate(key, window_start_utc, count) VALUES (?,?,?)",
                        (k, now.isoformat().replace("+00:00","Z"), 1))
            con.commit()
            return True, "ok"
        start = row[0]
        cnt = int(row[1] or 0)
        try:
            start_dt = datetime.fromisoformat(start.replace("Z","+00:00"))
        except Exception:
            start_dt = now
        if (now - start_dt).total_seconds() > window_seconds:
            con.execute("UPDATE site_form_rate SET window_start_utc=?, count=? WHERE key=?",
                        (now.isoformat().replace("+00:00","Z"), 1, k))
            con.commit()
            return True, "ok"
        if cnt >= limit:
            return False, "rate_limited"
        con.execute("UPDATE site_form_rate SET count=count+1 WHERE key=?", (k,))
        con.commit()
        return True, "ok"
    finally:
        con.close()

def add_submission(site_slug: str, form_type: str, data: Dict[str,Any]) -> int:
    ensure_tables()
    now = _utc_now()
    def clip(s: Any, n: int) -> str:
        s2 = ("" if s is None else str(s)).strip()
        return s2[:n]
    payload = {
        "site_slug": clip(site_slug, 80),
        "form_type": clip(form_type, 40),
        "name": clip(data.get("name"), 120),
        "phone": clip(data.get("phone"), 60),
        "email": clip(data.get("email"), 120),
        "message": clip(data.get("message") or data.get("notes"), 2000),
        "meta": data.get("meta") or {},
    }
    con = _con()
    try:
        con.execute('''INSERT INTO site_form_submissions(
            created_at_utc, updated_at_utc, site_slug, form_type, name, phone, email, message, payload_json, status
        ) VALUES (?,?,?,?,?,?,?,?,?,?)''',
        (now, now, payload["site_slug"], payload["form_type"], payload["name"], payload["phone"],
         payload["email"], payload["message"], json.dumps(payload, ensure_ascii=False), "new"))
        con.commit()
        rid = con.execute("SELECT last_insert_rowid()").fetchone()[0]
        return int(rid)
    finally:
        con.close()

def list_submissions(limit: int=200) -> List[Dict[str,Any]]:
    ensure_tables()
    con = _con()
    try:
        rows = con.execute('''SELECT id, created_at_utc, updated_at_utc, site_slug, form_type, name, phone, email, status
                              FROM site_form_submissions ORDER BY id DESC LIMIT ?''', (int(limit),)).fetchall()
        return [{
            "id": r[0], "created_at_utc": r[1], "updated_at_utc": r[2],
            "site_slug": r[3], "form_type": r[4], "name": r[5], "phone": r[6], "email": r[7],
            "status": r[8],
        } for r in rows]
    finally:
        con.close()

def get_submission(sub_id: int) -> Optional[Dict[str,Any]]:
    ensure_tables()
    con = _con()
    try:
        row = con.execute('''SELECT id, created_at_utc, updated_at_utc, site_slug, form_type, name, phone, email, message,
                             payload_json, status, status_note
                             FROM site_form_submissions WHERE id=?''', (int(sub_id),)).fetchone()
        if not row:
            return None
        payload = {}
        try:
            payload = json.loads(row[9] or "{}")
        except Exception:
            payload = {}
        return {
            "id": row[0], "created_at_utc": row[1], "updated_at_utc": row[2],
            "site_slug": row[3], "form_type": row[4], "name": row[5], "phone": row[6],
            "email": row[7], "message": row[8], "payload": payload,
            "status": row[10], "status_note": row[11] or ""
        }
    finally:
        con.close()

def update_status(sub_id: int, status: str, note: str=""):
    ensure_tables()
    con = _con()
    try:
        con.execute("UPDATE site_form_submissions SET status=?, status_note=?, updated_at_utc=? WHERE id=?",
                    ((status or "new")[:40], (note or "")[:400], _utc_now(), int(sub_id)))
        con.commit()
    finally:
        con.close()
