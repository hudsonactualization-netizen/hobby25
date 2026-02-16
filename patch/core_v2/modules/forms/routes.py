# Part 56 forms routes — PART56-20260213-90d39f9e
from __future__ import annotations
from flask import Blueprint, request, jsonify, redirect, render_template, session
from ..services import site_forms
from ..services.authz import require_role

bp = Blueprint("forms", __name__)

def _email():
    return (session.get("email") or "").strip().lower()

def _get_role(email: str) -> str:
    try:
        from ..services import db as dbs
        u = dbs.get_user(email)
        return (u or {}).get("role","user")
    except Exception:
        return "user"

def _ip():
    return request.headers.get("CF-Connecting-IP") or request.headers.get("X-Forwarded-For","").split(",")[0].strip() or request.remote_addr or ""

def _parse_payload():
    if request.is_json:
        return request.get_json(silent=True) or {}
    return {
        "name": request.form.get("name",""),
        "phone": request.form.get("phone",""),
        "email": request.form.get("email",""),
        "message": request.form.get("message","") or request.form.get("notes",""),
    }

def _validate(d: dict):
    msg = (d.get("message") or "").strip()
    name = (d.get("name") or "").strip()
    phone = (d.get("phone") or "").strip()
    email = (d.get("email") or "").strip()
    if len(msg) < 3:
        return False, "message_required"
    if not (phone or email):
        return False, "phone_or_email_required"
    if len(name) > 180 or len(msg) > 5000:
        return False, "too_long"
    return True, "ok"

def _accept(site_slug: str, form_type: str):
    site_slug = (site_slug or "").strip().lower()
    form_type = (form_type or "").strip().lower()
    d = _parse_payload()
    ok, why = _validate(d)
    if not ok:
        return jsonify({"ok": False, "error": why}), 400

    allowed, reason = site_forms.allow(_ip(), site_slug, form_type, limit=15, window_seconds=3600)
    if not allowed:
        return jsonify({"ok": False, "error": reason}), 429

    rid = site_forms.add_submission(site_slug, form_type, d)
    if (not request.is_json) and ("text/html" in request.headers.get("Accept","")):
        return redirect(f"/w/{site_slug}/thanks?id={rid}")
    return jsonify({"ok": True, "id": rid})

@bp.post("/w/<site_slug>/contact")
def site_contact(site_slug: str):
    return _accept(site_slug, "contact")

@bp.post("/w/<site_slug>/order")
def site_order(site_slug: str):
    return _accept(site_slug, "order")

@bp.get("/w/<site_slug>/thanks")
def thanks(site_slug: str):
    return render_template("site_thanks.html", site_slug=site_slug, sub_id=request.args.get("id",""))

@bp.get("/admin/forms")
@require_role("staff", get_role_fn=_get_role)
def inbox():
    items = site_forms.list_submissions(limit=300)
    return render_template("admin_forms_list.html", items=items)

@bp.get("/admin/forms/<int:sub_id>")
@require_role("staff", get_role_fn=_get_role)
def view(sub_id: int):
    item = site_forms.get_submission(sub_id)
    if not item:
        return "Not found", 404
    return render_template("admin_forms_view.html", item=item)

@bp.post("/admin/forms/<int:sub_id>/status")
@require_role("staff", get_role_fn=_get_role)
def set_status(sub_id: int):
    status = request.form.get("status","new")
    note = request.form.get("note","")
    site_forms.update_status(sub_id, status, note)
    return redirect(f"/admin/forms/{sub_id}")
