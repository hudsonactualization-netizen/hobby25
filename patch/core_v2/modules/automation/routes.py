from __future__ import annotations
# Part 36 fresh build: PART36-20260213-fdc0d7a9
from flask import Blueprint, render_template, request, redirect, session
import json

from ..services.settings_io import merge_defaults, read_settings
from ..services import db as dbs
from ..services.automation_engine import list_rules, create_rule, toggle_rule, dispatch

bp = Blueprint("automation_admin", __name__, url_prefix="/admin")

def _email() -> str:
    return (session.get("email") or "").strip().lower()

def _role() -> str:
    try:
        u = dbs.get_user(_email())
        return (u.get("role") or "user") if u else "user"
    except Exception:
        return "user"

def _require_admin():
    return bool(_email()) and _role() == "admin"

def _db_path():
    try:
        return dbs.DB_PATH
    except Exception:
        import os
        return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "core_v2.db"))

@bp.get("/automation")
def automation_home():
    if not _require_admin():
        return redirect("/login?next=/admin/automation")
    settings = merge_defaults(read_settings())
    rules = list_rules(_db_path())
    return render_template("admin_automation.html", settings=settings, rules=rules, build_id="PART36-20260213-fdc0d7a9")

@bp.route("/automation/new", methods=["GET","POST"])
def automation_new():
    if not _require_admin():
        return redirect("/login?next=/admin/automation/new")
    settings = merge_defaults(read_settings())
    msg = None
    if request.method == "POST":
        name = (request.form.get("name") or "").strip() or "Rule"
        event_type = (request.form.get("event_type") or "").strip()
        action_type = (request.form.get("action_type") or "").strip()
        condition_raw = (request.form.get("condition_json") or "").strip() or "{}"
        action_raw = (request.form.get("action_payload_json") or "").strip() or "{}"
        try:
            condition = json.loads(condition_raw)
            action_payload = json.loads(action_raw)
            create_rule(_db_path(), created_by=_email(), name=name, event_type=event_type, condition=condition, action_type=action_type, action_payload=action_payload, enabled=True)
            return redirect("/admin/automation")
        except Exception as e:
            msg = str(e)
    return render_template("admin_automation_new.html", settings=settings, error=msg, build_id="PART36-20260213-fdc0d7a9")

@bp.post("/automation/<rule_id>/toggle")
def automation_toggle(rule_id: str):
    if not _require_admin():
        return redirect("/login?next=/admin/automation")
    toggle_rule(_db_path(), rule_id)
    return redirect("/admin/automation")

@bp.post("/automation/test")
def automation_test():
    if not _require_admin():
        return redirect("/login?next=/admin/automation")
    event_type = (request.form.get("event_type") or "").strip()
    payload_raw = (request.form.get("payload_json") or "").strip() or "{}"
    try:
        payload = json.loads(payload_raw)
    except Exception:
        payload = {}
    result = dispatch(_db_path(), event_type=event_type, actor_email=_email(), payload=payload)
    session["_automation_test_result"] = json.dumps(result, ensure_ascii=False)
    return redirect("/admin/automation")
