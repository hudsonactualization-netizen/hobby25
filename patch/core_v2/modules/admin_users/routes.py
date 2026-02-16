# Admin users management — PART52-20260213-eabde1eb
from __future__ import annotations
from flask import Blueprint, render_template, request, redirect, session, abort
from ..services import db as dbs
from ..services.authz import require_role

bp = Blueprint("admin_users", __name__)

def _get_role(email: str) -> str:
    u = dbs.get_user(email)
    return (u or {}).get("role","user")

@bp.get("/admin/users")
@require_role("staff", get_role_fn=_get_role)
def users_list():
    rows = []
    try:
        rows = dbs.list_users()
    except Exception:
        u = dbs.get_user((session.get("email") or "").strip().lower())
        rows = [u] if u else []
    return render_template("admin_users.html", users=rows, me=(session.get("email") or ""))

@bp.post("/admin/users/<path:email>/role")
@require_role("admin", get_role_fn=_get_role)
def set_role(email: str):
    new_role = (request.form.get("role") or "user").strip().lower()
    if new_role not in ("user","staff","admin"):
        abort(400)
    dbs.set_user_role(email.strip().lower(), new_role)
    return redirect("/admin/users")
