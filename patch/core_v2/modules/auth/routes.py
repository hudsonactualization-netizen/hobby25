from __future__ import annotations
from flask import Blueprint, render_template, request, redirect, url_for, session
from ..services import auth as authsvc
from ..services import db as dbs
from ..services.settings_io import read_settings, merge_defaults
from ..modules.payments.routes import DEFAULT_ADMIN_TOKEN

bp = Blueprint("auth", __name__, url_prefix="")

def _admin_token():
    s = merge_defaults(read_settings())
    return (s.get("admin_token") or DEFAULT_ADMIN_TOKEN).strip()

def current_user():
    email = (session.get("email") or "").strip().lower()
    if not email:
        return None
    return dbs.get_user(email)

def require_login():
    return bool(session.get("email"))

def is_admin():
    u = current_user()
    return bool(u and u.get("role") == "admin" and u.get("status") == "active")

def allow_admin_via_token_or_role():
    token = (request.args.get("token") or "").strip()
    if token and token == _admin_token():
        return True
    return is_admin()

@bp.get("/signup")
def signup_page():
    return render_template("auth_signup.html", settings=merge_defaults(read_settings()), error=None)

@bp.post("/signup")
def signup_post():
    email = (request.form.get("email") or "").strip().lower()
    pw = (request.form.get("password") or "").strip()
    try:
        # First user can become admin if no admins exist (bootstrap)
        admins = dbs.count_admins()
        role = "admin" if admins == 0 else "user"
        authsvc.create_user(email, pw, role=role)
        session["email"] = email
        return redirect(url_for("dashboard.home"))
    except Exception as e:
        return render_template("auth_signup.html", settings=merge_defaults(read_settings()), error=str(e)), 400

@bp.get("/login")
def login_page():
    return render_template("auth_login.html", settings=merge_defaults(read_settings()), error=None)

@bp.post("/login")
def login_post():
    email = (request.form.get("email") or "").strip().lower()
    pw = (request.form.get("password") or "").strip()
    u = authsvc.authenticate(email, pw)
    if not u:
        return render_template("auth_login.html", settings=merge_defaults(read_settings()), error="Invalid login."), 401
    session["email"] = email
    return redirect(url_for("dashboard.home"))

@bp.get("/logout")
def logout():
    session.pop("email", None)
    return redirect(url_for("auth.login_page"))

@bp.get("/account")
def account():
    u = current_user()
    if not u:
        return redirect(url_for("auth.login_page"))
    return render_template("auth_account.html", settings=merge_defaults(read_settings()), user=u)

@bp.get("/admin/users")
def admin_users():
    if not allow_admin_via_token_or_role():
        return render_template("admin_denied.html", settings=merge_defaults(read_settings())), 403
    token = request.args.get("token","")
    rows = dbs.list_users(limit=500)
    return render_template("admin_users.html", settings=merge_defaults(read_settings()), rows=rows, token=token, is_admin=is_admin())

@bp.post("/admin/users/<email>/set")
def admin_users_set(email: str):
    if not allow_admin_via_token_or_role():
        return {"ok": False, "error": "forbidden"}, 403
    token = request.args.get("token","")
    role = (request.form.get("role") or "user").strip().lower()
    status = (request.form.get("status") or "active").strip().lower()
    if role not in ("user","admin"): role = "user"
    if status not in ("active","disabled"): status = "active"
    dbs.set_user_role_status(email=email, role=role, status=status)
    return redirect(url_for("auth.admin_users", token=token))
