# Part 37: PART37-20260213-ca8d99e1
from __future__ import annotations
from flask import Blueprint, render_template, request, redirect, session
from ..services import db as dbs
from ..services.notifications_db import list_notifications, add_notification, mark_status
from ..services.notifier import send_notification
from ..services.settings_io import merge_defaults, read_settings

bp = Blueprint("notifications_admin", __name__, url_prefix="/admin")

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

@bp.get("/notifications")
def notifications_home():
    if not _require_admin():
        return redirect("/login?next=/admin/notifications")
    settings = merge_defaults(read_settings())
    notifs = list_notifications(_db_path())
    return render_template("admin_notifications.html", settings=settings, notifs=notifs, build_id="PART37-20260213-ca8d99e1")

@bp.route("/notifications/new", methods=["GET","POST"])
def notifications_new():
    if not _require_admin():
        return redirect("/login?next=/admin/notifications/new")
    settings = merge_defaults(read_settings())
    msg = None
    if request.method == "POST":
        channel = (request.form.get("channel") or "internal").strip().lower()
        audience = (request.form.get("audience") or "admin").strip()
        title = (request.form.get("title") or "GrowBiz").strip()
        body = (request.form.get("body") or "").strip()
        try:
            add_notification(_db_path(), created_by=_email(), channel=channel, audience=audience, title=title, body=body)
            return redirect("/admin/notifications")
        except Exception as e:
            msg = str(e)
    return render_template("admin_notifications_new.html", settings=settings, error=msg, build_id="PART37-20260213-ca8d99e1")

@bp.post("/notifications/<notif_id>/send")
def notifications_send(notif_id: str):
    if not _require_admin():
        return redirect("/login?next=/admin/notifications")
    send_notification(_db_path(), notif_id)
    return redirect("/admin/notifications")

@bp.post("/notifications/<notif_id>/retry")
def notifications_retry(notif_id: str):
    if not _require_admin():
        return redirect("/login?next=/admin/notifications")
    mark_status(_db_path(), notif_id, "queued", "")
    send_notification(_db_path(), notif_id)
    return redirect("/admin/notifications")
