# Part 48: PART48-20260213-0f41f7c5
from __future__ import annotations
import os, sqlite3, json
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

try:
    from . import db as dbs
    DB_PATH = dbs.DB_PATH
except Exception:
    DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "settings.db")

def _utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00","Z")

def _con():
    return sqlite3.connect(DB_PATH)

def _tables(con) -> set:
    rows = con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
    return set(r[0] for r in rows)

def ensure_tables():
    con = _con()
    try:
        con.execute("""
        CREATE TABLE IF NOT EXISTS copilot_actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at_utc TEXT NOT NULL,
            actor_email TEXT,
            kind TEXT NOT NULL,
            payload_json TEXT NOT NULL,
            status TEXT NOT NULL,
            status_detail TEXT
        )""")
        con.commit()
    finally:
        con.close()

def _safe_fetch(con, sql: str, args=(), limit: int=50):
    try:
        return con.execute(sql, args).fetchall()[:limit]
    except Exception:
        return []

def collect_context(email: Optional[str]=None) -> Dict[str, Any]:
    con = _con()
    try:
        t = _tables(con)
        ctx: Dict[str, Any] = {"tables": sorted(list(t))}

        if "leads" in t:
            ctx["leads_recent"] = [
                {"id":r[0],"name":r[1],"status":r[5],"channel":r[6],"created_at_utc":r[7]}
                for r in _safe_fetch(con, "SELECT id, name, phone, email, notes, status, channel, created_at_utc FROM leads ORDER BY created_at_utc DESC LIMIT 15")
            ]

        if "invoices" in t:
            ctx["invoices_recent"] = [
                {"id":r[0],"client_name":r[1],"total":r[4],"status":r[6],"created_at_utc":r[7]}
                for r in _safe_fetch(con, "SELECT id, client_name, client_email, items_json, total, currency, status, created_at_utc FROM invoices ORDER BY created_at_utc DESC LIMIT 10")
            ]

        if "bookings" in t:
            ctx["bookings_recent"] = [
                {"id":r[0],"name":r[1],"service":r[4],"status":r[6],"created_at_utc":r[7]}
                for r in _safe_fetch(con, "SELECT id, name, phone, email, service, datetime_text, status, created_at_utc FROM bookings ORDER BY created_at_utc DESC LIMIT 10")
            ]

        if "referrals" in t:
            ctx["referrals_recent"] = [
                {"id":r[0],"ref_code":r[1],"referrer":r[2],"status":r[5],"created_at_utc":r[6]}
                for r in _safe_fetch(con, "SELECT id, ref_code, referrer_email, referee_email, reward, status, created_at_utc FROM referrals ORDER BY created_at_utc DESC LIMIT 10")
            ]

        if "security_events" in t:
            ctx["security_recent"] = [
                {"created_at_utc":r[0],"kind":r[1],"ip":r[2],"actor":r[3],"path":r[4],"detail":r[5]}
                for r in _safe_fetch(con, "SELECT created_at_utc, kind, ip, actor, path, detail FROM security_events ORDER BY id DESC LIMIT 12")
            ]

        return ctx
    finally:
        con.close()

def suggest(email: Optional[str]=None) -> List[Dict[str, Any]]:
    """Heuristic suggestions. Later replace with LLM."""
    ensure_tables()
    ctx = collect_context(email=email)
    s: List[Dict[str, Any]] = []

    leads = ctx.get("leads_recent", [])
    for lead in leads:
        if str(lead.get("status","")).lower() in ("new","triage","open",""):
            s.append({
                "title": "Follow up lead: " + str(lead.get("name","Lead")),
                "kind": "lead_followup",
                "priority": "high",
                "suggested_action": {"type": "open_url", "url": "/leads/" + str(lead.get("id"))},
                "meta": lead
            })
            break

    invs = ctx.get("invoices_recent", [])
    for inv in invs:
        if str(inv.get("status","")).lower() in ("draft","unpaid","sent","pending"):
            s.append({
                "title": "Send / remind invoice #" + str(inv.get("id")),
                "kind": "invoice_remind",
                "priority": "medium",
                "suggested_action": {"type":"open_url","url": "/invoices/" + str(inv.get("id"))},
                "meta": inv
            })
            break

    books = ctx.get("bookings_recent", [])
    for b in books:
        if str(b.get("status","")).lower() in ("new","pending",""):
            s.append({
                "title": "Confirm booking: " + str(b.get("service","Service")),
                "kind": "booking_confirm",
                "priority": "medium",
                "suggested_action": {"type":"open_url","url": "/book/" + str(b.get("id"))},
                "meta": b
            })
            break

    sec = ctx.get("security_recent", [])
    if any(e.get("kind") == "rate_limit" for e in sec):
        s.append({
            "title": "Review rate-limit events and blocked IPs",
            "kind": "security_review",
            "priority": "low",
            "suggested_action": {"type":"open_url","url": "/admin/security"},
            "meta": {"count": sum(1 for e in sec if e.get("kind") == "rate_limit")}
        })

    if not s:
        s.append({
            "title": "All clear. No urgent actions right now.",
            "kind": "noop",
            "priority": "low",
            "suggested_action": {"type":"none"},
            "meta": {}
        })
    return s

def record_action(actor_email: str, kind: str, payload: Dict[str, Any], status: str="queued", status_detail: str=""):
    ensure_tables()
    con = _con()
    try:
        con.execute(
            "INSERT INTO copilot_actions (created_at_utc, actor_email, kind, payload_json, status, status_detail) VALUES (?,?,?,?,?,?)",
            (_utc_now(), actor_email or "", kind, json.dumps(payload or {}), status, status_detail or ""),
        )
        con.commit()
    finally:
        con.close()
