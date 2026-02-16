# Part 43: PART43-20260213-54647b29
from flask import Blueprint, jsonify, render_template, redirect, session
from ..services import db as dbs
from ..services.usage_meter import list_today
from ..services.entitlements import feature_enabled_for_request

bp = Blueprint("usage_admin", __name__, url_prefix="")

def _email() -> str:
    return (session.get("email") or "").strip().lower()

def _role() -> str:
    try:
        u = dbs.get_user(_email())
        return (u.get("role") or "user") if u else "user"
    except Exception:
        return "user"

def _require_login(next_path="/admin/usage"):
    if not _email():
        return redirect("/login?next=" + next_path)
    return None

@bp.get("/__whoami")
def whoami():
    r = _require_login("/__whoami")
    if r: return r
    u = dbs.get_user(_email()) or {"email": _email(), "plan": "free"}
    return jsonify({
        "email": u.get("email"),
        "plan": (u.get("plan") or "free"),
        "role": (u.get("role") or "user"),
        "workspace_id": session.get("workspace_id"),
        "features_ok_for_/leads": feature_enabled_for_request("/leads"),
    })

@bp.get("/admin/usage")
def usage_page():
    r = _require_login("/admin/usage")
    if r: return r
    if _role() != "admin":
        return redirect("/")
    rows = list_today(dbs.DB_PATH, limit=500)
    return render_template("admin_usage.html", rows=rows, build_id="PART43-20260213-54647b29")
