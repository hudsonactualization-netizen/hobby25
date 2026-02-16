from __future__ import annotations
# Part 36 fresh build: PART36-20260213-fdc0d7a9
import sqlite3, json, time, uuid
from typing import Any, Dict, List, Optional

def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

def _ensure(con: sqlite3.Connection):
    con.execute("""CREATE TABLE IF NOT EXISTS automation_rules (
        rule_id TEXT PRIMARY KEY,
        created_at_utc TEXT NOT NULL,
        created_by TEXT NOT NULL,
        enabled INTEGER NOT NULL DEFAULT 1,
        name TEXT NOT NULL,
        event_type TEXT NOT NULL,
        condition_json TEXT NOT NULL,
        action_type TEXT NOT NULL,
        action_payload_json TEXT NOT NULL
    )""")
    con.execute("CREATE INDEX IF NOT EXISTS idx_rules_event ON automation_rules(event_type)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_rules_enabled ON automation_rules(enabled)")
    con.execute("""CREATE TABLE IF NOT EXISTS internal_notifications (
        notif_id TEXT PRIMARY KEY,
        created_at_utc TEXT NOT NULL,
        audience TEXT NOT NULL,
        title TEXT NOT NULL,
        body TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'new'
    )""")
    con.commit()

def _json(s: str, default):
    try:
        return json.loads(s) if s else default
    except Exception:
        return default

def list_rules(db_path: str) -> List[Dict[str, Any]]:
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    try:
        _ensure(con)
        rows = con.execute("SELECT * FROM automation_rules ORDER BY created_at_utc DESC").fetchall()
        return [dict(r) for r in rows]
    finally:
        con.close()

def create_rule(db_path: str, created_by: str, name: str, event_type: str, condition: Dict[str, Any], action_type: str, action_payload: Dict[str, Any], enabled: bool=True) -> str:
    con = sqlite3.connect(db_path)
    try:
        _ensure(con)
        rid = uuid.uuid4().hex[:10]
        con.execute(
            "INSERT INTO automation_rules (rule_id, created_at_utc, created_by, enabled, name, event_type, condition_json, action_type, action_payload_json) VALUES (?,?,?,?,?,?,?,?,?)",
            (rid, _now(), (created_by or 'admin').lower(), 1 if enabled else 0, name.strip() or 'Rule', event_type.strip(), json.dumps(condition or {}, ensure_ascii=False), action_type.strip(), json.dumps(action_payload or {}, ensure_ascii=False))
        )
        con.commit()
        return rid
    finally:
        con.close()

def toggle_rule(db_path: str, rule_id: str) -> bool:
    con = sqlite3.connect(db_path)
    try:
        _ensure(con)
        row = con.execute("SELECT enabled FROM automation_rules WHERE rule_id=?", (rule_id,)).fetchone()
        if not row:
            return False
        new_val = 0 if int(row[0] or 0) else 1
        con.execute("UPDATE automation_rules SET enabled=? WHERE rule_id=?", (new_val, rule_id))
        con.commit()
        return True
    finally:
        con.close()

def _match_condition(condition: Dict[str, Any], payload: Dict[str, Any], actor_email: str) -> bool:
    if not condition:
        return True
    if condition.get("actor_email_equals"):
        return (actor_email or "").lower() == str(condition["actor_email_equals"]).lower()
    field = condition.get("field")
    if not field:
        return True
    val = payload.get(field)
    if "equals" in condition:
        return str(val) == str(condition["equals"])
    if "contains" in condition:
        return str(condition["contains"]).lower() in str(val).lower()
    if "exists" in condition:
        want = bool(condition["exists"])
        return (field in payload) if want else (field not in payload)
    return True

def _notify(con: sqlite3.Connection, audience: str, title: str, body: str):
    nid = uuid.uuid4().hex[:10]
    con.execute(
        "INSERT INTO internal_notifications (notif_id, created_at_utc, audience, title, body, status) VALUES (?,?,?,?,?,?)",
        (nid, _now(), audience, title, body, "new")
    )

def dispatch(db_path: str, event_type: str, actor_email: str="", payload: Optional[Dict[str, Any]]=None) -> Dict[str, Any]:
    payload = payload or {}
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    try:
        _ensure(con)
        rules = con.execute(
            "SELECT * FROM automation_rules WHERE enabled=1 AND event_type=? ORDER BY created_at_utc ASC",
            (event_type,)
        ).fetchall()
        applied = []
        for r in rules:
            cond = _json(r["condition_json"], {})
            if not _match_condition(cond, payload, actor_email):
                continue
            action_type = r["action_type"]
            action_payload = _json(r["action_payload_json"], {})
            result = _execute_action(con, db_path, action_type, action_payload, actor_email, payload, rule_id=r["rule_id"], rule_name=r["name"])
            applied.append({"rule_id": r["rule_id"], "name": r["name"], "action_type": action_type, "result": result})
        con.commit()
        return {"ok": True, "event_type": event_type, "applied": applied}
    finally:
        con.close()

def _execute_action(con: sqlite3.Connection, db_path: str, action_type: str, action_payload: Dict[str, Any], actor_email: str, payload: Dict[str, Any], rule_id: str, rule_name: str) -> Dict[str, Any]:
    if action_type == "grant_credits":
        target = (action_payload.get("target_email") or actor_email or "").lower()
        amount = int(action_payload.get("amount") or 0)
        if not target or amount <= 0:
            _notify(con, "admin", "Automation error", f"{rule_name}: invalid grant_credits payload")
            return {"ok": False, "error": "invalid payload"}
        try:
            from .credits import add_credits
            add_credits(db_path, target_email=target, amount=amount, reason=f"auto:{rule_id}")
            _notify(con, target, "Credits granted", f"+{amount} credits (automation: {rule_name})")
            return {"ok": True, "target": target, "amount": amount}
        except Exception as e:
            _notify(con, "admin", "Credits module missing/failed", f"{rule_name}: {e}")
            return {"ok": False, "error": str(e)}

    if action_type == "create_document":
        try:
            from .docs_db import create_document
            doc = create_document(
                db_path,
                created_by=(actor_email or "system"),
                doc_type=str(action_payload.get("doc_type") or "doc"),
                title=str(action_payload.get("title") or "Auto document"),
                client_name=str(action_payload.get("client_name") or ""),
                fields=action_payload.get("fields") or {},
                body_text=str(action_payload.get("body_text") or "")
            )
            return {"ok": True, "doc_id": doc.get("doc_id")}
        except Exception as e:
            _notify(con, "admin", "Document create fallback", f"{rule_name}: {e}")
            return {"ok": False, "error": str(e)}

    if action_type == "send_internal_notification":
        audience = (action_payload.get("audience") or "admin").strip()
        title = str(action_payload.get("title") or f"Automation: {rule_name}")
        try:
            body = str(action_payload.get("body") or json.dumps(payload, ensure_ascii=False)[:2000])
        except Exception:
            body = str(action_payload.get("body") or "")
        _notify(con, audience, title, body)
        return {"ok": True}

    if action_type == "queue_heavy_task":
        _notify(con, "admin", "Heavy task queued (placeholder)", f"{rule_name}: {json.dumps(action_payload, ensure_ascii=False)}")
        return {"ok": True, "note": "placeholder"}

    _notify(con, "admin", "Unknown automation action", f"{rule_name}: action_type={action_type}")
    return {"ok": False, "error": "unknown action"}
