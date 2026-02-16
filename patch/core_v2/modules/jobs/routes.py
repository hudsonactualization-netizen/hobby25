from __future__ import annotations
import json
from flask import Blueprint, render_template, request, redirect, url_for, jsonify
from ..services.settings_io import read_settings, merge_defaults
from ..services import jobs as jobsvc
from ..services import db as dbs
from ..modules.payments.routes import DEFAULT_ADMIN_TOKEN

bp = Blueprint("jobs", __name__, url_prefix="")

def _admin_token():
    s = merge_defaults(read_settings())
    return (s.get("admin_token") or DEFAULT_ADMIN_TOKEN).strip()

def _is_admin_role():
    try:
        from flask import session
        email = (session.get("email") or "").strip().lower()
        if not email: return False
        u = dbs.get_user(email)
        return bool(u and u.get("role") == "admin" and u.get("status") == "active")
    except Exception:
        return False

def _require_admin():
    token = (request.args.get("token") or "").strip()
    if token and token == _admin_token():
        return True
    return _is_admin_role()

@bp.get("/admin/jobs")
def admin_jobs():
    if not _require_admin():
        return render_template("admin_denied.html", settings=merge_defaults(read_settings())), 403
    token = request.args.get("token","")
    rows = jobsvc.list_jobs(limit=300)
    mw = (merge_defaults(read_settings()).get("maintenance_window") or {})
    return render_template("admin_jobs.html", settings=merge_defaults(read_settings()), rows=rows, token=token, mw=mw, heavy_allowed=jobsvc.allow_heavy_now())

@bp.route("/admin/jobs/new", methods=["GET","POST"])
def admin_jobs_new():
    if not _require_admin():
        return render_template("admin_denied.html", settings=merge_defaults(read_settings())), 403
    token = request.args.get("token","")
    if request.method == "POST":
        job_type = (request.form.get("job_type") or "").strip()
        payload_raw = (request.form.get("payload_json") or "{}").strip()
        priority = int((request.form.get("priority") or "100").strip() or 100)
        try:
            payload = json.loads(payload_raw or "{}")
            jid = jobsvc.enqueue(job_type, payload, created_by="admin", priority=priority)
            return redirect(url_for("jobs.admin_jobs", token=token))
        except Exception as e:
            return render_template("admin_jobs_new.html", settings=merge_defaults(read_settings()), token=token, error=str(e)), 400
    return render_template("admin_jobs_new.html", settings=merge_defaults(read_settings()), token=token, error=None)

@bp.get("/admin/jobs/run-once")
def admin_jobs_run_once():
    if not _require_admin():
        return {"ok": False, "error": "forbidden"}, 403
    # Run one worker iteration
    from ..worker import worker_once
    res = worker_once()
    return jsonify(res)
