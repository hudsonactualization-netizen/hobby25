from __future__ import annotations
# Part 34 fresh build: PART34-20260213-3977e469
import sqlite3, json, time, uuid
from typing import Any, Dict, List, Optional, Tuple

def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

def _ensure(con: sqlite3.Connection):
    con.execute("""CREATE TABLE IF NOT EXISTS system_events (
        event_id TEXT PRIMARY KEY,
        created_at_utc TEXT NOT NULL,
        actor_email TEXT,
        actor_role TEXT,
        event_type TEXT NOT NULL,
        object_type TEXT,
        object_id TEXT,
        meta_json TEXT NOT NULL
    )""")
    con.execute("""CREATE INDEX IF NOT EXISTS idx_events_time ON system_events(created_at_utc)""")
    con.execute("""CREATE INDEX IF NOT EXISTS idx_events_actor ON system_events(actor_email)""")
    con.execute("""CREATE INDEX IF NOT EXISTS idx_events_type ON system_events(event_type)""")
    con.commit()

def log_event(db_path: str, event_type: str, actor_email: str="", actor_role: str="", object_type: str="", object_id: str="", meta: Optional[Dict[str, Any]]=None) -> str:
    con = sqlite3.connect(db_path)
    try:
        _ensure(con)
        eid = uuid.uuid4().hex[:12]
        con.execute(
            "INSERT INTO system_events (event_id, created_at_utc, actor_email, actor_role, event_type, object_type, object_id, meta_json) VALUES (?,?,?,?,?,?,?,?)",
            (eid, _now(), (actor_email or "").lower(), actor_role or "", event_type, object_type or "", object_id or "", json.dumps(meta or {}, ensure_ascii=False))
        )
        con.commit()
        return eid
    finally:
        con.close()

def list_events(db_path: str, limit: int=100, actor_email: Optional[str]=None) -> List[Dict[str, Any]]:
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    try:
        _ensure(con)
        if actor_email:
            rows = con.execute(
                "SELECT * FROM system_events WHERE actor_email=? ORDER BY created_at_utc DESC LIMIT ?",
                ((actor_email or "").lower(), int(limit))
            ).fetchall()
        else:
            rows = con.execute(
                "SELECT * FROM system_events ORDER BY created_at_utc DESC LIMIT ?",
                (int(limit),)
            ).fetchall()
        return [dict(r) for r in rows]
    finally:
        con.close()

def _count(con: sqlite3.Connection, sql: str, params: Tuple[Any, ...]=()) -> int:
    r = con.execute(sql, params).fetchone()
    return int(r[0] or 0)

def compute_kpis(db_path: str, scope_email: Optional[str]=None) -> Dict[str, Any]:
    # Best-effort: if other tables don't exist yet, we still return safe zeros.
    con = sqlite3.connect(db_path)
    try:
        _ensure(con)
        email = (scope_email or "").lower().strip()

        # Events
        if email:
            events_total = _count(con, "SELECT COUNT(*) FROM system_events WHERE actor_email=?", (email,))
            events_7d = _count(con, "SELECT COUNT(*) FROM system_events WHERE actor_email=? AND created_at_utc >= datetime('now','-7 days')", (email,))
        else:
            events_total = _count(con, "SELECT COUNT(*) FROM system_events")
            events_7d = _count(con, "SELECT COUNT(*) FROM system_events WHERE created_at_utc >= datetime('now','-7 days')")

        # Optional tables in CoreV2
        def table_exists(name: str) -> bool:
            r = con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (name,)).fetchone()
            return bool(r)

        users_total = 0
        if table_exists("users"):
            if email:
                users_total = _count(con, "SELECT COUNT(*) FROM users WHERE email=?", (email,))
            else:
                users_total = _count(con, "SELECT COUNT(*) FROM users")

        invoices_total = 0
        if table_exists("invoices"):
            if email and table_exists("invoices"):
                # invoices table may have created_by; if not, just count all
                cols = [r[1] for r in con.execute("PRAGMA table_info(invoices)").fetchall()]
                if "created_by" in cols:
                    invoices_total = _count(con, "SELECT COUNT(*) FROM invoices WHERE created_by=?", (email,))
                else:
                    invoices_total = _count(con, "SELECT COUNT(*) FROM invoices")
            else:
                invoices_total = _count(con, "SELECT COUNT(*) FROM invoices")

        docs_total = 0
        if table_exists("documents"):
            cols = [r[1] for r in con.execute("PRAGMA table_info(documents)").fetchall()]
            if email and "created_by" in cols:
                docs_total = _count(con, "SELECT COUNT(*) FROM documents WHERE created_by=?", (email,))
            else:
                docs_total = _count(con, "SELECT COUNT(*) FROM documents")

        leads_total = 0
        if table_exists("leads"):
            cols = [r[1] for r in con.execute("PRAGMA table_info(leads)").fetchall()]
            if email and "created_by" in cols:
                leads_total = _count(con, "SELECT COUNT(*) FROM leads WHERE created_by=?", (email,))
            else:
                leads_total = _count(con, "SELECT COUNT(*) FROM leads")

        bookings_total = 0
        if table_exists("bookings"):
            cols = [r[1] for r in con.execute("PRAGMA table_info(bookings)").fetchall()]
            if email and "created_by" in cols:
                bookings_total = _count(con, "SELECT COUNT(*) FROM bookings WHERE created_by=?", (email,))
            else:
                bookings_total = _count(con, "SELECT COUNT(*) FROM bookings")

        # Derived KPI: activity score (simple, explainable)
        activity_score = (docs_total * 2) + (invoices_total * 3) + (leads_total * 2) + (bookings_total * 2) + (events_7d * 1)

        return {
            "scope": "user" if email else "system",
            "scope_email": email if email else None,
            "events_total": events_total,
            "events_last_7d": events_7d,
            "users_total": users_total,
            "documents_total": docs_total,
            "invoices_total": invoices_total,
            "leads_total": leads_total,
            "bookings_total": bookings_total,
            "activity_score": activity_score,
        }
    finally:
        con.close()
