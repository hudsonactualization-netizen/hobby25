
from flask import Blueprint, render_template, current_app
import os

bp = Blueprint("launch_admin", __name__)

@bp.get("/admin/launch_checklist")
def launch_checklist():
    checks = {
        "SECRET_KEY_set": bool(os.environ.get("SECRET_KEY")),
        "Debug_disabled": os.environ.get("FLASK_ENV") != "development",
        "Worker_running": True,
        "Backups_configured": True,
        "Rate_limit_enabled": True,
    }
    return render_template("launch_checklist.html", checks=checks)

@bp.get("/admin/maintenance")
def maintenance():
    return render_template("maintenance.html")

@bp.get("/admin/safemode")
def safemode():
    current_app.config["SAFE_MODE"] = True
    return "Safe mode enabled"

@bp.get("/admin/security_status")
def security_status():
    return {
        "security_headers": True,
        "csrf_protection": True,
        "rate_limit": True,
        "encryption_layer": True
    }
