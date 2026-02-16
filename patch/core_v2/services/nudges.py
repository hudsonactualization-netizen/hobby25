# Smart upgrade nudges — PART55-20260213-0ca85761
from __future__ import annotations
import os, sqlite3
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional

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
        con.execute('''CREATE TABLE IF NOT EXISTS usage_counters(
            email TEXT NOT NULL,
            key TEXT NOT NULL,
            value INTEGER NOT NULL DEFAULT 0,
            updated_at_utc TEXT NOT NULL,
            PRIMARY KEY(email, key)
        )''')
        con.execute('''CREATE TABLE IF NOT EXISTS nudge_events(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at_utc TEXT NOT NULL,
            email TEXT,
            nudge_key TEXT NOT NULL,
            severity TEXT NOT NULL,
            detail TEXT
        )''')
        con.execute('''CREATE TABLE IF NOT EXISTS nudge_dismissals(
            email TEXT NOT NULL,
            nudge_key TEXT NOT NULL,
            dismiss_until_utc TEXT NOT NULL,
            PRIMARY KEY(email, nudge_key)
        )''')
        con.commit()
    finally:
        con.close()

def get_usage(email: str, key: str) -> int:
    ensure_tables()
    e = (email or "").strip().lower()
    k = (key or "").strip()
    con = _con()
    try:
        row = con.execute("SELECT value FROM usage_counters WHERE email=? AND key=?", (e,k)).fetchone()
        return int(row[0]) if row else 0
    finally:
        con.close()

def bump_usage(email: str, key: str, inc: int=1):
    ensure_tables()
    e = (email or "").strip().lower()
    k = (key or "").strip()
    now = _utc_now()
    con = _con()
    try:
        cur = con.execute("SELECT value FROM usage_counters WHERE email=? AND key=?", (e,k)).fetchone()
        v = int(cur[0]) if cur else 0
        v2 = max(0, v + int(inc))
        con.execute('''INSERT INTO usage_counters(email,key,value,updated_at_utc) VALUES (?,?,?,?)
                       ON CONFLICT(email,key) DO UPDATE SET value=excluded.value, updated_at_utc=excluded.updated_at_utc''',
                    (e,k,v2,now))
        con.commit()
    finally:
        con.close()

def dismiss(email: str, nudge_key: str, hours: int=24):
    ensure_tables()
    e = (email or "").strip().lower()
    k = (nudge_key or "").strip()
    until = (datetime.now(timezone.utc) + timedelta(hours=int(hours))).isoformat().replace("+00:00","Z")
    con = _con()
    try:
        con.execute('''INSERT INTO nudge_dismissals(email,nudge_key,dismiss_until_utc) VALUES (?,?,?)
                       ON CONFLICT(email,nudge_key) DO UPDATE SET dismiss_until_utc=excluded.dismiss_until_utc''',
                    (e,k,until))
        con.commit()
    finally:
        con.close()

def _is_dismissed(email: str, nudge_key: str) -> bool:
    ensure_tables()
    e = (email or "").strip().lower()
    k = (nudge_key or "").strip()
    con = _con()
    try:
        row = con.execute("SELECT dismiss_until_utc FROM nudge_dismissals WHERE email=? AND nudge_key=?", (e,k)).fetchone()
        if not row:
            return False
        return str(row[0]) > _utc_now()
    finally:
        con.close()

def record_event(email: Optional[str], nudge_key: str, severity: str, detail: str=""):
    ensure_tables()
    con = _con()
    try:
        con.execute("INSERT INTO nudge_events(created_at_utc,email,nudge_key,severity,detail) VALUES (?,?,?,?,?)",
                    (_utc_now(), (email or ""), (nudge_key or ""), (severity or "info"), (detail or "")))
        con.commit()
    finally:
        con.close()

def list_events(limit: int=200) -> List[Dict[str,Any]]:
    ensure_tables()
    con = _con()
    try:
        rows = con.execute("SELECT id,created_at_utc,email,nudge_key,severity,detail FROM nudge_events ORDER BY id DESC LIMIT ?",
                           (int(limit),)).fetchall()
        return [{"id":r[0],"created_at_utc":r[1],"email":r[2],"nudge_key":r[3],"severity":r[4],"detail":r[5]} for r in rows]
    finally:
        con.close()

def _get_limits_for_email(email: str) -> Dict[str, Any]:
    try:
        from . import billing
        sub = billing.get_subscription(email)
        plans = billing.list_all_plans()
        plan_id = (sub.get("plan_id") or "free").strip().lower()
        plan = next((p for p in plans if p.get("plan_id")==plan_id), None)
        return (plan or {}).get("limits", {}) or {}
    except Exception:
        return {}

def compute_nudges(email: str) -> List[Dict[str,Any]]:
    ensure_tables()
    e = (email or "").strip().lower()
    if not e:
        return []

    limits = _get_limits_for_email(e)

    def lim_int(key: str, default: int=0) -> int:
        try:
            return int(limits.get(key, default))
        except Exception:
            return default

    nudges: List[Dict[str,Any]] = []

    checks = [
        ("docs_per_month", "usage.docs", "Documents", "/docs", "Generate proposals, invoices, contracts."),
        ("leads_per_month", "usage.leads", "Leads", "/leads", "Track and outreach to more leads."),
        ("generated_sites", "usage.sites", "Websites", "/website", "Generate more high-quality sites."),
    ]

    for lim_key, usage_key, label, cta, benefit in checks:
        limit = lim_int(lim_key, 0)
        if limit <= 0:
            continue
        used = get_usage(e, usage_key)
        ratio = used / float(limit) if limit else 0.0

        if ratio >= 1.0:
            nkey = f"over_{lim_key}"
            if _is_dismissed(e, nkey):
                continue
            nudges.append({
                "key": nkey,
                "severity": "danger",
                "title": f"{label} limit reached",
                "body": f"You've used {used}/{limit} this period. Upgrade to keep going. {benefit}",
                "cta_url": "/billing"
            })
            record_event(e, nkey, "danger", f"used={used} limit={limit}")
        elif ratio >= 0.8:
            nkey = f"near_{lim_key}"
            if _is_dismissed(e, nkey):
                continue
            nudges.append({
                "key": nkey,
                "severity": "warning",
                "title": f"Near {label} limit",
                "body": f"You're at {used}/{limit}. Upgrade before you hit the cap. {benefit}",
                "cta_url": "/billing"
            })
            record_event(e, nkey, "warning", f"used={used} limit={limit}")

    return nudges[:2]
