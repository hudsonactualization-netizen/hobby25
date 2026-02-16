# Billing v2 service — PART53-20260213-7dac33b5
from __future__ import annotations
import os, sqlite3, json
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

try:
    from . import db as dbs
    DB_PATH = dbs.DB_PATH
except Exception:
    DB_PATH = os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "settings.db"))

DB_PATH = os.path.abspath(DB_PATH)

STATES = ["trial", "active", "grace", "suspended"]
DEFAULT_PLAN_ID = "free"

def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00","Z")

def _con():
    return sqlite3.connect(DB_PATH)

def ensure_tables():
    con = _con()
    try:
        con.execute("""
        CREATE TABLE IF NOT EXISTS plans (
            plan_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            price_kes INTEGER NOT NULL DEFAULT 0,
            billing_period TEXT NOT NULL DEFAULT 'monthly',
            features_json TEXT NOT NULL DEFAULT '{}',
            limits_json TEXT NOT NULL DEFAULT '{}',
            is_public INTEGER NOT NULL DEFAULT 1,
            updated_at_utc TEXT NOT NULL
        )""")
        con.execute("""
        CREATE TABLE IF NOT EXISTS subscriptions (
            email TEXT PRIMARY KEY,
            plan_id TEXT NOT NULL,
            state TEXT NOT NULL,
            started_at_utc TEXT NOT NULL,
            renew_at_utc TEXT,
            grace_until_utc TEXT,
            suspended_at_utc TEXT,
            updated_at_utc TEXT NOT NULL
        )""")
        con.execute("""
        CREATE TABLE IF NOT EXISTS upgrade_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at_utc TEXT NOT NULL,
            email TEXT NOT NULL,
            from_plan TEXT NOT NULL,
            to_plan TEXT NOT NULL,
            note TEXT,
            status TEXT NOT NULL DEFAULT 'queued'
        )""")
        con.execute("""
        CREATE TABLE IF NOT EXISTS billing_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at_utc TEXT NOT NULL,
            email TEXT,
            kind TEXT NOT NULL,
            detail TEXT
        )""")
        con.commit()
        _seed_default_plans(con)
    finally:
        con.close()

def _seed_default_plans(con):
    now = _utc_now()
    existing = con.execute("SELECT plan_id FROM plans").fetchall()
    if existing:
        return
    defaults = [
        ("free","Free",0,"monthly", json.dumps({"sites":"1 theme","docs":"limited","support":"community"}), json.dumps({"generated_sites":1,"docs_per_month":10,"leads_per_month":25}), 1, now),
        ("starter","Starter",1999,"monthly", json.dumps({"sites":"3 themes","docs":"more","support":"email"}), json.dumps({"generated_sites":3,"docs_per_month":60,"leads_per_month":200}), 1, now),
        ("pro","Pro",4999,"monthly", json.dumps({"sites":"premium","docs":"unlimited-ish","support":"priority"}), json.dumps({"generated_sites":10,"docs_per_month":300,"leads_per_month":2000}), 1, now),
    ]
    con.executemany("INSERT INTO plans(plan_id,name,price_kes,billing_period,features_json,limits_json,is_public,updated_at_utc) VALUES (?,?,?,?,?,?,?,?)", defaults)
    con.commit()

def list_public_plans() -> List[Dict[str,Any]]:
    ensure_tables()
    con = _con()
    try:
        rows = con.execute("SELECT plan_id,name,price_kes,billing_period,features_json,limits_json,is_public,updated_at_utc FROM plans WHERE is_public=1 ORDER BY price_kes ASC").fetchall()
        return [_plan_row(r) for r in rows]
    finally:
        con.close()

def list_all_plans() -> List[Dict[str,Any]]:
    ensure_tables()
    con = _con()
    try:
        rows = con.execute("SELECT plan_id,name,price_kes,billing_period,features_json,limits_json,is_public,updated_at_utc FROM plans ORDER BY price_kes ASC").fetchall()
        return [_plan_row(r) for r in rows]
    finally:
        con.close()

def _plan_row(r):
    return {
        "plan_id": r[0],
        "name": r[1],
        "price_kes": int(r[2] or 0),
        "billing_period": r[3] or "monthly",
        "features": json.loads(r[4] or "{}"),
        "limits": json.loads(r[5] or "{}"),
        "is_public": int(r[6] or 0),
        "updated_at_utc": r[7] or ""
    }

def save_plan(plan_id: str, name: str, price_kes: int, billing_period: str, is_public: int, features: Dict[str,Any], limits: Dict[str,Any]):
    ensure_tables()
    pid = (plan_id or "").strip().lower()
    if not pid:
        raise ValueError("plan_id required")
    now = _utc_now()
    con = _con()
    try:
        con.execute("""
            INSERT INTO plans(plan_id,name,price_kes,billing_period,features_json,limits_json,is_public,updated_at_utc)
            VALUES (?,?,?,?,?,?,?,?)
            ON CONFLICT(plan_id) DO UPDATE SET
              name=excluded.name,
              price_kes=excluded.price_kes,
              billing_period=excluded.billing_period,
              features_json=excluded.features_json,
              limits_json=excluded.limits_json,
              is_public=excluded.is_public,
              updated_at_utc=excluded.updated_at_utc
        """, (pid, name.strip() or pid, int(price_kes or 0), (billing_period or "monthly").strip(), json.dumps(features or {}), json.dumps(limits or {}), int(is_public or 0), now))
        con.commit()
        add_event(None, "plan_saved", f"{pid}")
    finally:
        con.close()

def get_subscription(email: str) -> Dict[str,Any]:
    ensure_tables()
    e = (email or "").strip().lower()
    con = _con()
    try:
        row = con.execute("SELECT email,plan_id,state,started_at_utc,renew_at_utc,grace_until_utc,suspended_at_utc,updated_at_utc FROM subscriptions WHERE email=?", (e,)).fetchone()
        if not row:
            now = _utc_now()
            con.execute("INSERT INTO subscriptions(email,plan_id,state,started_at_utc,renew_at_utc,grace_until_utc,suspended_at_utc,updated_at_utc) VALUES (?,?,?,?,?,?,?,?)",
                        (e, DEFAULT_PLAN_ID, "trial", now, None, None, None, now))
            con.commit()
            add_event(e, "sub_created", DEFAULT_PLAN_ID)
            return {"email": e, "plan_id": DEFAULT_PLAN_ID, "state":"trial"}
        return {
            "email": row[0],
            "plan_id": row[1],
            "state": row[2],
            "started_at_utc": row[3],
            "renew_at_utc": row[4],
            "grace_until_utc": row[5],
            "suspended_at_utc": row[6],
            "updated_at_utc": row[7],
        }
    finally:
        con.close()

def set_subscription(email: str, plan_id: str, state: str):
    ensure_tables()
    e = (email or "").strip().lower()
    pid = (plan_id or DEFAULT_PLAN_ID).strip().lower()
    st = (state or "trial").strip().lower()
    if st not in STATES:
        raise ValueError("invalid state")
    now = _utc_now()
    con = _con()
    try:
        con.execute("""
            INSERT INTO subscriptions(email,plan_id,state,started_at_utc,updated_at_utc)
            VALUES (?,?,?,?,?)
            ON CONFLICT(email) DO UPDATE SET
              plan_id=excluded.plan_id,
              state=excluded.state,
              updated_at_utc=excluded.updated_at_utc
        """, (e, pid, st, now, now))
        con.commit()
        add_event(e, "sub_set", f"{pid}:{st}")
    finally:
        con.close()

def create_upgrade_request(email: str, to_plan: str, note: str="") -> int:
    ensure_tables()
    sub = get_subscription(email)
    now = _utc_now()
    con = _con()
    try:
        con.execute("INSERT INTO upgrade_requests(created_at_utc,email,from_plan,to_plan,note,status) VALUES (?,?,?,?,?,?)",
                    (now, (email or "").strip().lower(), sub.get("plan_id",DEFAULT_PLAN_ID), (to_plan or "").strip().lower(), (note or "").strip(), "queued"))
        con.commit()
        rid = con.execute("SELECT last_insert_rowid()").fetchone()[0]
        add_event(email, "upgrade_requested", f"{sub.get('plan_id')}->{to_plan}")
        return int(rid)
    finally:
        con.close()

def list_upgrade_requests(limit: int=200) -> List[Dict[str,Any]]:
    ensure_tables()
    con = _con()
    try:
        rows = con.execute("SELECT id,created_at_utc,email,from_plan,to_plan,note,status FROM upgrade_requests ORDER BY id DESC LIMIT ?", (int(limit),)).fetchall()
        return [{"id":r[0],"created_at_utc":r[1],"email":r[2],"from_plan":r[3],"to_plan":r[4],"note":r[5] or "", "status":r[6]} for r in rows]
    finally:
        con.close()

def set_upgrade_status(req_id: int, status: str):
    ensure_tables()
    st = (status or "queued").strip().lower()
    if st not in ("queued","done","rejected"):
        raise ValueError("bad status")
    con = _con()
    try:
        con.execute("UPDATE upgrade_requests SET status=? WHERE id=?", (st, int(req_id)))
        con.commit()
        add_event(None, "upgrade_status", f"{req_id}:{st}")
    finally:
        con.close()

def add_event(email: Optional[str], kind: str, detail: str=""):
    con = _con()
    try:
        con.execute("INSERT INTO billing_events(created_at_utc,email,kind,detail) VALUES (?,?,?,?)", (_utc_now(), (email or ""), (kind or ""), (detail or "")))
        con.commit()
    finally:
        con.close()
