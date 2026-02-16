# PATCH: Part 28 auto-grant on payment approval
# (This file replaces core_v2/modules/payments/routes.py from Part 27 with an upgraded version.)

import json
from flask import Blueprint, render_template, request, redirect, url_for
from ..services import db as dbs
from ..services.settings_io import read_settings, write_settings, merge_defaults
from ..services.entitlements import grant_plan

bp = Blueprint("payments", __name__, url_prefix="")

DEFAULT_ADMIN_TOKEN = "ADMIN12345"

def _admin_token():
    s = read_settings()
    return (s.get("admin_token") or DEFAULT_ADMIN_TOKEN).strip()

def _require_admin():
    token = (request.args.get("token") or "").strip()
    return token == _admin_token()

@bp.get("/pay")
def pay_info():
    settings = merge_defaults(read_settings())
    return render_template("pay_info.html", settings=settings)

@bp.route("/pay/submit", methods=["GET","POST"])
def pay_submit():
    settings = merge_defaults(read_settings())
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        amount = (request.form.get("amount") or "").strip()
        method = (request.form.get("method") or "").strip()
        tx = (request.form.get("tx_code") or "").strip().upper()
        note = (request.form.get("note") or "").strip()
        related = (request.form.get("related") or "").strip()

        if not email or "@" not in email:
            return render_template("pay_submit.html", settings=settings, error="Enter a valid email."), 400
        if not tx or len(tx) < 6:
            return render_template("pay_submit.html", settings=settings, error="Enter a valid transaction code."), 400

        pid = dbs.add_payment_proof({
            "email": email,
            "amount": amount,
            "method": method,
            "tx_code": tx,
            "note": note,
            "related": related,
            "status": "pending"
        })
        return render_template("pay_submitted.html", settings=settings, proof_id=pid)

    related = (request.args.get("invoice") or request.args.get("related") or "").strip()
    return render_template("pay_submit.html", settings=settings, error=None, related=related)

@bp.get("/admin/payments")
def admin_payments():
    if not _require_admin():
        return render_template("admin_denied.html", settings=merge_defaults(read_settings())), 403
    settings = merge_defaults(read_settings())
    rows = dbs.list_payment_proofs(limit=500)
    return render_template("admin_payments.html", settings=settings, rows=rows, token=request.args.get("token",""))

def _plan_from_related(settings: dict, related: str) -> str:
    # if related matches a plan key, use it; else starter
    related = (related or "").strip().lower()
    plans = (settings.get("entitlements", {}).get("plans") or {})
    if related in plans:
        return related
    # also accept "starter", "pro" in note-like text
    for k in plans.keys():
        if k in related and len(k) > 1:
            return k
    return "starter"

@bp.post("/admin/payments/<proof_id>/set")
def admin_payments_set(proof_id: str):
    if not _require_admin():
        return {"ok": False, "error": "forbidden"}, 403
    new_status = (request.form.get("status") or "").strip()
    if new_status not in ("pending","approved","declined"):
        return {"ok": False, "error": "bad status"}, 400
    # update proof
    dbs.set_payment_status(proof_id, new_status)

    # if approved, auto-grant plan for that email
    if new_status == "approved":
        settings = merge_defaults(read_settings())
        proof = dbs.get_payment_proof(proof_id)
        if proof and proof.get("email"):
            plan = _plan_from_related(settings, proof.get("related",""))
            # starting credits for paid members
            start_credits = int((settings.get("entitlements", {}).get("starting_credits") or {}).get(plan, 0) or 0)
            grant_plan(proof["email"], plan, credits=start_credits, actor="payments")

    return redirect(url_for("payments.admin_payments", token=request.args.get("token","")))

@bp.route("/admin/settings/pricing", methods=["GET","POST"])
def admin_pricing():
    if not _require_admin():
        return render_template("admin_denied.html", settings=merge_defaults(read_settings())), 403

    settings = merge_defaults(read_settings())
    token = request.args.get("token","")

    if request.method == "POST":
        admin_token = (request.form.get("admin_token") or "").strip() or DEFAULT_ADMIN_TOKEN
        pay_title = (request.form.get("pay_title") or "").strip()
        pay_body = (request.form.get("pay_body") or "").strip()
        hide_pricing = (request.form.get("hide_pricing") or "on").strip() == "on"

        plans = []
        for i in range(1, 6):
            name = (request.form.get(f"plan_{i}_name") or "").strip()
            price = (request.form.get(f"plan_{i}_price") or "").strip()
            desc = (request.form.get(f"plan_{i}_desc") or "").strip()
            if name:
                plans.append({"name": name, "price": price, "desc": desc})

        settings["admin_token"] = admin_token
        settings["payments"]["title"] = pay_title or settings["payments"]["title"]
        settings["payments"]["instructions"] = pay_body or settings["payments"]["instructions"]
        settings["pricing"]["hide_pricing_until_value"] = bool(hide_pricing)
        settings["pricing"]["plans"] = plans

        write_settings(settings)
        settings = merge_defaults(read_settings())
        return render_template("admin_pricing.html", settings=settings, token=admin_token, saved=True)

    return render_template("admin_pricing.html", settings=settings, token=_admin_token(), saved=False)
