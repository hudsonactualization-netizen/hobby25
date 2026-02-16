from __future__ import annotations
# Part 30 fresh build: FRESHBUILD-20260213-227f6c88
from flask import Blueprint, render_template, redirect, request, session
from ...services.settings_io import read_settings, merge_defaults
from ...services import db as dbs

bp = Blueprint("appdash", __name__, url_prefix="")

def _email() -> str:
    return (session.get("email") or "").strip().lower()

def _require_login():
    if not _email():
        return False
    try:
        u = dbs.get_user(_email())
        return bool(u and u.get("status") == "active")
    except Exception:
        return True

def _user() -> dict:
    try:
        return dbs.get_user(_email()) or {"email": _email(), "status":"active"}
    except Exception:
        return {"email": _email(), "status":"active"}

def _plan_and_credits(u: dict):
    plan = (u.get("plan") or "free").strip().lower()
    try:
        credits = int(u.get("credits") or 0)
    except Exception:
        credits = 0
    return plan, credits

@bp.get("/app")
def app_home():
    if not _require_login():
        return redirect("/login?next=/app")

    settings = merge_defaults(read_settings())
    u = _user()
    plan, credits = _plan_and_credits(u)

    recent_invoices = []
    recent_bookings = []
    recent_leads = []
    ref = {"ref_code":"", "signups":0, "credits_earned":0}

    try:
        recent_invoices = dbs.list_invoices(limit=5, email=u.get("email"))
    except Exception:
        pass
    try:
        recent_bookings = dbs.list_bookings(limit=5)
    except Exception:
        pass
    try:
        recent_leads = dbs.list_leads(limit=5)
    except Exception:
        pass
    try:
        ref = dbs.get_referral_summary(email=u.get("email"))
    except Exception:
        pass

    return render_template(
        "app_home.html",
        settings=settings,
        user=u,
        plan=plan,
        credits=credits,
        recent_invoices=recent_invoices,
        recent_bookings=recent_bookings,
        recent_leads=recent_leads,
        ref=ref,
        build_id="FRESHBUILD-20260213-227f6c88"
    )

@bp.route("/upgrade", methods=["GET","POST"])
def upgrade():
    if not _require_login():
        return redirect("/login?next=/upgrade")

    settings = merge_defaults(read_settings())
    u = _user()
    plan, credits = _plan_and_credits(u)

    pricing = (settings.get("pricing") or {})
    plans = pricing.get("plans") or []
    hide_prices = bool(pricing.get("hide_pricing_until_value", True))

    if request.method == "POST":
        chosen = (request.form.get("plan") or "").strip()
        if not chosen:
            return render_template(
                "upgrade.html",
                settings=settings,
                user=u,
                plan=plan,
                credits=credits,
                plans=plans,
                hide_prices=hide_prices,
                error="Please choose a plan.",
                build_id="FRESHBUILD-20260213-227f6c88"
            ), 400

        pay_id = None
        try:
            pay_id = dbs.create_payment_request(email=u.get("email"), plan=chosen)
        except Exception:
            pass

        return render_template(
            "upgrade_pending.html",
            settings=settings,
            user=u,
            plan=plan,
            credits=credits,
            chosen=chosen,
            pay_id=pay_id,
            build_id="FRESHBUILD-20260213-227f6c88"
        )

    return render_template(
        "upgrade.html",
        settings=settings,
        user=u,
        plan=plan,
        credits=credits,
        plans=plans,
        hide_prices=hide_prices,
        error=None,
        build_id="FRESHBUILD-20260213-227f6c88"
    )
