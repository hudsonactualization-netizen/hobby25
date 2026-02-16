from flask import Blueprint, render_template, request, redirect, url_for
from ..services.settings_io import read_settings, merge_defaults
from ..services.entitlements import grant_plan, add_credits
from ..services import db as dbs
from ..modules.payments.routes import DEFAULT_ADMIN_TOKEN

bp = Blueprint("members", __name__, url_prefix="")

def _admin_token():
    s = merge_defaults(read_settings())
    return (s.get("admin_token") or DEFAULT_ADMIN_TOKEN).strip()

def _is_admin_role():
    # Session email is set by Part 29 auth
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

@bp.get("/admin/members")
def admin_members():
    if not _require_admin():
        return render_template("admin_denied.html", settings=merge_defaults(read_settings())), 403
    token = request.args.get("token","")
    rows = dbs.list_memberships(limit=500)
    return render_template("admin_members.html", settings=merge_defaults(read_settings()), rows=rows, token=token)

@bp.route("/admin/members/grant", methods=["GET","POST"])
def admin_members_grant():
    if not _require_admin():
        return render_template("admin_denied.html", settings=merge_defaults(read_settings())), 403
    s = merge_defaults(read_settings())
    token = request.args.get("token","")
    plans = list((s.get("entitlements", {}).get("plans") or {}).keys()) or ["free","starter","pro"]
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        plan = (request.form.get("plan") or "free").strip().lower()
        credits = int((request.form.get("credits") or "0").strip() or 0)
        if email and "@" in email:
            grant_plan(email, plan, credits=credits, actor="admin")
        return redirect(url_for("members.admin_members", token=token))
    return render_template("admin_members_grant.html", settings=s, plans=plans, token=token)

@bp.post("/admin/members/<email>/credits")
def admin_member_credits(email: str):
    if not _require_admin():
        return {"ok": False, "error": "forbidden"}, 403
    token = request.args.get("token","")
    delta = int((request.form.get("delta") or "0").strip() or 0)
    if delta:
        add_credits(email, delta, actor="admin")
    return redirect(url_for("members.admin_members", token=token))
