# Part 47: PART47-20260213-c894c805
from __future__ import annotations
from flask import Blueprint, request, session, redirect, render_template
from ..services import security
from ..services import db as dbs

bp = Blueprint("security_admin", __name__, url_prefix="/admin")

def _email():
    return (session.get("email") or "").strip().lower()

def _role():
    try:
        u = dbs.get_user(_email())
        return (u.get("role") or "user") if u else "user"
    except Exception:
        return "user"

def _require_admin():
    if not _email():
        return redirect("/login?next=/admin/security")
    if _role() != "admin":
        return redirect("/")
    return None

@bp.get("/security")
def security_home():
    r = _require_admin()
    if r: return r
    data = security.admin_security_overview(limit=250)
    return render_template("admin_security.html", events=data["events"], blocks=data["blocks"])

@bp.post("/security/unblock")
def security_unblock():
    r = _require_admin()
    if r: return r
    ip = (request.form.get("ip") or "").strip()
    if ip:
        security.unblock_ip(ip)
        security.log_event("admin_unblock", ip, actor=_email(), path="/admin/security/unblock", detail="manual unblock")
    return redirect("/admin/security")
