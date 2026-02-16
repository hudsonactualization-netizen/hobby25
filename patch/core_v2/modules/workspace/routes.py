# Part 42: PART42-20260213-6f981303
from flask import Blueprint, render_template, redirect, session
from ..services import db as dbs
from ..services.workspaces import ensure_workspace_for_user, list_workspaces

bp = Blueprint("workspace", __name__, url_prefix="")

def _email() -> str:
    return (session.get("email") or "").strip().lower()

def _require_login(next_path="/workspace"):
    if not _email():
        return redirect("/login?next=" + next_path)
    return None

def _role() -> str:
    try:
        u = dbs.get_user(_email())
        return (u.get("role") or "user") if u else "user"
    except Exception:
        return "user"

@bp.get("/workspace")
def workspace_home():
    r = _require_login("/workspace")
    if r: return r

    # Always ensure a workspace exists (no login edits needed)
    wid = session.get("workspace_id")
    if not wid:
        wid = ensure_workspace_for_user(dbs.DB_PATH, _email())
        session["workspace_id"] = wid

    user = dbs.get_user(_email()) or {"email": _email(), "plan": "free"}
    return render_template("workspace_home.html", user=user, workspace_id=wid, build_id="PART42-20260213-6f981303")

@bp.get("/admin/workspaces")
def admin_workspaces():
    r = _require_login("/admin/workspaces")
    if r: return r
    if _role() != "admin":
        return redirect("/")
    items = list_workspaces(dbs.DB_PATH)
    return render_template("admin_workspaces.html", items=items, build_id="PART42-20260213-6f981303")
