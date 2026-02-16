from flask import Blueprint, request, render_template, redirect
from ..services.secrets import set_secret, list_secrets

bp = Blueprint("secrets", __name__)

@bp.get("/admin/secrets")
def secrets_page():
    keys = list_secrets()
    return render_template("admin_secrets.html", keys=keys)

@bp.post("/admin/secrets")
def secrets_save():
    key = request.form.get("key","").strip()
    val = request.form.get("value","").strip()
    if key and val:
        set_secret(key, val)
    return redirect("/admin/secrets")
