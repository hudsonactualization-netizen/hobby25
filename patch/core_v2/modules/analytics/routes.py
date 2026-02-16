from __future__ import annotations
# Part 34 fresh build: PART34-20260213-3977e469
from flask import Blueprint, render_template, session, redirect, jsonify
import json

from ..services.settings_io import merge_defaults, read_settings
from ..services import db as dbs
from ..services.analytics_engine import list_events, compute_kpis, log_event

bp = Blueprint("analytics", __name__, url_prefix="")

def _email() -> str:
    return (session.get("email") or "").strip().lower()

def _role() -> str:
    try:
        u = dbs.get_user(_email())
        return (u.get("role") or "user") if u else "user"
    except Exception:
        return "user"

def _require_login():
    return bool(_email())

def _db_path():
    try:
        return dbs.DB_PATH
    except Exception:
        import os
        return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "core_v2.db"))

@bp.get("/analytics")
def analytics_home():
    if not _require_login():
        return redirect("/login?next=/analytics")
    settings = merge_defaults(read_settings())
    role = _role()
    # Scope: admin sees system; user sees self
    scope_email = None if role == "admin" else _email()

    # Emit a view event (safe / low noise, once per session)
    if not session.get("_seen_analytics"):
        session["_seen_analytics"] = True
        try:
            log_event(_db_path(), "analytics_view", actor_email=_email(), actor_role=role, object_type="page", object_id="/analytics", meta={"build":"PART34-20260213-3977e469"})
        except Exception:
            pass

    kpis = compute_kpis(_db_path(), scope_email=scope_email)
    return render_template("analytics_home.html", settings=settings, kpis=kpis, role=role, build_id="PART34-20260213-3977e469")

@bp.get("/analytics/events")
def analytics_events():
    if not _require_login():
        return redirect("/login?next=/analytics/events")
    settings = merge_defaults(read_settings())
    role = _role()
    scope_email = None if role == "admin" else _email()
    events = list_events(_db_path(), limit=120, actor_email=scope_email)
    return render_template("analytics_events.html", settings=settings, events=events, role=role, build_id="PART34-20260213-3977e469")

@bp.get("/analytics/kpis")
def analytics_kpis():
    if not _require_login():
        return redirect("/login?next=/analytics/kpis")
    settings = merge_defaults(read_settings())
    role = _role()
    scope_email = None if role == "admin" else _email()
    kpis = compute_kpis(_db_path(), scope_email=scope_email)
    return render_template("analytics_kpis.html", settings=settings, kpis=kpis, role=role, build_id="PART34-20260213-3977e469")

@bp.get("/analytics/export.json")
def analytics_export_json():
    if not _require_login():
        return redirect("/login?next=/analytics/export.json")
    role = _role()
    if role != "admin":
        return "Forbidden", 403
    kpis = compute_kpis(_db_path(), scope_email=None)
    events = list_events(_db_path(), limit=500, actor_email=None)
    return jsonify({"build":"PART34-20260213-3977e469","kpis":kpis,"events":events})
