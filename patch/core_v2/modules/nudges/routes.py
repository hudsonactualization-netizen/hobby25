# Part 55 nudges routes — PART55-20260213-0ca85761
from __future__ import annotations
from flask import Blueprint, jsonify, session, redirect, render_template, request
from ..services import nudges
from ..services.authz import require_role

bp = Blueprint("nudges", __name__)

def _email():
    return (session.get("email") or "").strip().lower()

def _get_role(email: str) -> str:
    try:
        from ..services import db as dbs
        u = dbs.get_user(email)
        return (u or {}).get("role","user")
    except Exception:
        return "user"

@bp.get("/__nudges")
@require_role("user", get_role_fn=_get_role)
def debug_nudges():
    return jsonify(nudges.compute_nudges(_email()))

@bp.post("/nudges/dismiss/<key>")
@require_role("user", get_role_fn=_get_role)
def dismiss(key: str):
    nudges.dismiss(_email(), key, hours=24)
    return redirect(request.referrer or "/")

@bp.get("/admin/nudges")
@require_role("staff", get_role_fn=_get_role)
def admin_nudges():
    events = nudges.list_events(limit=200)
    return render_template("admin_nudges.html", events=events)
