# Billing routes — PART53-20260213-7dac33b5
from __future__ import annotations
from flask import Blueprint, render_template, request, redirect, session, abort
from ..services import billing
from ..services.authz import require_role

bp = Blueprint("billing", __name__)

def _email():
    return (session.get("email") or "").strip().lower()

def _get_role(email: str) -> str:
    try:
        from ..services import db as dbs
        u = dbs.get_user(email)
        return (u or {}).get("role","user")
    except Exception:
        return "user"

@bp.get("/billing")
@require_role("user", get_role_fn=_get_role)
def billing_home():
    sub = billing.get_subscription(_email())
    plans = billing.list_public_plans()
    return render_template("billing.html", sub=sub, plans=plans)

@bp.post("/billing/upgrade")
@require_role("user", get_role_fn=_get_role)
def billing_upgrade():
    to_plan = (request.form.get("plan_id") or "").strip().lower()
    note = (request.form.get("note") or "").strip()
    if not to_plan:
        abort(400)
    billing.create_upgrade_request(_email(), to_plan, note)
    return redirect("/billing?requested=1")

@bp.get("/admin/billing")
@require_role("staff", get_role_fn=_get_role)
def admin_billing():
    reqs = billing.list_upgrade_requests()
    plans = billing.list_all_plans()
    return render_template("admin_billing.html", reqs=reqs, plans=plans)

@bp.post("/admin/billing/set")
@require_role("admin", get_role_fn=_get_role)
def admin_set_sub():
    email = (request.form.get("email") or "").strip().lower()
    plan_id = (request.form.get("plan_id") or "free").strip().lower()
    state = (request.form.get("state") or "active").strip().lower()
    req_id = (request.form.get("req_id") or "").strip()
    if not email:
        abort(400)
    billing.set_subscription(email, plan_id, state)
    if req_id:
        try:
            billing.set_upgrade_status(int(req_id), "done")
        except Exception:
            pass
    return redirect("/admin/billing")

@bp.get("/admin/plans")
@require_role("staff", get_role_fn=_get_role)
def admin_plans():
    plans = billing.list_all_plans()
    return render_template("admin_plans.html", plans=plans)

@bp.post("/admin/plans/save")
@require_role("admin", get_role_fn=_get_role)
def admin_plans_save():
    pid = request.form.get("plan_id","").strip().lower()
    name = request.form.get("name","").strip()
    price_kes = int((request.form.get("price_kes","0") or "0").strip() or 0)
    period = request.form.get("billing_period","monthly").strip()
    is_public = 1 if request.form.get("is_public","") else 0

    def parse_kv(txt: str):
        out = {}
        for line in (txt or "").splitlines():
            line = line.strip()
            if not line or ":" not in line:
                continue
            k,v = line.split(":",1)
            out[k.strip()] = v.strip()
        return out

    features = parse_kv(request.form.get("features",""))
    limits = parse_kv(request.form.get("limits",""))
    billing.save_plan(pid, name, price_kes, period, is_public, features, limits)
    return redirect("/admin/plans")
