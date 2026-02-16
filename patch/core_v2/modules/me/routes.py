# Part 41: PART41-20260213-5953cbaa
from flask import Blueprint, render_template, redirect, session
from ..services import db as dbs

bp = Blueprint("me_portal", __name__, url_prefix="")

def _email() -> str:
    return (session.get("email") or "").strip().lower()

def _require_login():
    if not _email():
        return redirect("/login?next=/me")
    return None

def _count(table: str) -> int:
    try:
        return dbs.count_rows(table)
    except Exception:
        return 0

@bp.get("/me")
def me_home():
    r = _require_login()
    if r: return r

    stats = {
        "invoices": _count("invoices"),
        "leads": _count("leads"),
        "bookings": _count("bookings"),
        "referrals": _count("referrals"),
        "payments": _count("payments"),
        "documents": _count("documents") if hasattr(dbs, "count_rows") else 0,
    }

    user = dbs.get_user(_email()) or {"email": _email(), "plan": "free"}
    return render_template("me_dashboard.html", user=user, stats=stats, build_id="PART41-20260213-5953cbaa")

@bp.get("/me/upgrade")
def me_upgrade():
    r = _require_login()
    if r: return r

    user = dbs.get_user(_email()) or {"email": _email(), "plan": "free"}
    return render_template("me_upgrade.html", user=user, build_id="PART41-20260213-5953cbaa")
