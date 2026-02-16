from flask import Blueprint, render_template, current_app
from ...services import db as dbs

bp = Blueprint("dashboard", __name__, url_prefix="")

@bp.get("/")
def home():
    settings = current_app.config.get("SETTINGS", {})
    inv = dbs.list_invoices(9999)
    bk = dbs.list_bookings(9999)
    leads = dbs.list_leads(9999)
    dbs.ensure_demo_referrer()
    wallet = dbs.wallet_get("demo@growbiz.local")
    metrics = {
        "leads_total": len(leads),
        "bookings_total": len(bk),
        "invoices_total": len(inv),
        "credits": wallet.get("credits", 0)
    }
    return render_template("dashboard.html", settings=settings, metrics=metrics)
