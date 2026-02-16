from flask import Blueprint, render_template, request, redirect
from datetime import datetime, timedelta
import json, os

bp = Blueprint("revenue", __name__)

DATA_FILE = "core_v2/data/revenue.json"

def _load():
    if not os.path.exists(DATA_FILE):
        return {"coupons": [], "renewals": []}
    return json.load(open(DATA_FILE))

def _save(data):
    json.dump(data, open(DATA_FILE, "w"), indent=2)

@bp.route("/admin/revenue")
def admin_revenue():
    data = _load()
    return render_template("admin_revenue.html", data=data)

@bp.route("/admin/revenue/coupon", methods=["POST"])
def create_coupon():
    data = _load()
    code = request.form.get("code").upper()
    discount = int(request.form.get("discount", 0))
    data["coupons"].append({
        "code": code,
        "discount_percent": discount,
        "created_at": datetime.utcnow().isoformat()
    })
    _save(data)
    return redirect("/admin/revenue")

@bp.route("/admin/revenue/renew/<slug>")
def simulate_renew(slug):
    data = _load()
    data["renewals"].append({
        "slug": slug,
        "renewed_at": datetime.utcnow().isoformat(),
        "next_due": (datetime.utcnow()+timedelta(days=30)).isoformat()
    })
    _save(data)
    return redirect("/admin/revenue")
