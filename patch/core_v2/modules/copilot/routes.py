# Part 48: PART48-20260213-0f41f7c5
from __future__ import annotations
from flask import Blueprint, request, session, jsonify, render_template, redirect
from ..services import copilot
from ..services import db as dbs

bp = Blueprint("copilot", __name__)

def _email():
    return (session.get("email") or "").strip().lower()

def _role():
    try:
        u = dbs.get_user(_email())
        return (u.get("role") or "user") if u else "user"
    except Exception:
        return "user"

@bp.get("/copilot")
def copilot_home():
    suggestions = copilot.suggest(email=_email() or None)
    return render_template("copilot.html", suggestions=suggestions, is_admin=(_role()=="admin"))

@bp.get("/api/copilot/suggestions")
def copilot_api():
    return jsonify(copilot.suggest(email=_email() or None))

@bp.get("/admin/copilot")
def admin_copilot():
    if not _email():
        return redirect("/login?next=/admin/copilot")
    if _role() != "admin":
        return redirect("/")
    suggestions = copilot.suggest(email=_email())
    return render_template("admin_copilot.html", suggestions=suggestions)

@bp.post("/admin/copilot/action")
def admin_copilot_action():
    if not _email():
        return redirect("/login?next=/admin/copilot")
    if _role() != "admin":
        return redirect("/")
    kind = (request.form.get("kind") or "").strip()
    url = (request.form.get("url") or "").strip()
    payload = {"kind": kind, "url": url, "note": (request.form.get("note") or "").strip()}
    copilot.record_action(_email(), kind=kind or "unknown", payload=payload, status="queued", status_detail="Recorded by admin")
    if url.startswith("/"):
        return redirect(url)
    return redirect("/admin/copilot")
