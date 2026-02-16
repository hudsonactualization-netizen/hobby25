# Part 40: PART40-20260213-c506cdd0
from flask import Blueprint, render_template, request, redirect, session
from ..services.config_dynamic import get_config, save_config
from ..services import db as dbs

bp = Blueprint("admin_config", __name__, url_prefix="/admin")

def _email() -> str:
    return (session.get("email") or "").strip().lower()

def _role() -> str:
    try:
        u = dbs.get_user(_email())
        return (u.get("role") or "user") if u else "user"
    except Exception:
        return "user"

def _require_admin() -> bool:
    return bool(_email()) and _role() == "admin"

@bp.get("/config")
def config_page():
    if not _require_admin():
        return redirect("/login?next=/admin/config")
    cfg = get_config()
    return render_template("admin_config_panel.html", cfg=cfg, build_id="PART40-20260213-c506cdd0")

@bp.post("/config/save")
def config_save():
    if not _require_admin():
        return redirect("/login?next=/admin/config")
    cfg = get_config()

    def _b(name: str) -> bool:
        return (request.form.get(name) or "").lower() in ("1","true","on","yes")

    # Prices
    cfg["plans"]["pro"]["price"] = int(request.form.get("pro_price") or cfg["plans"]["pro"]["price"])
    cfg["plans"]["elite"]["price"] = int(request.form.get("elite_price") or cfg["plans"]["elite"]["price"])

    # Feature toggles
    cfg["features"]["leadgen"] = _b("feat_leadgen")
    cfg["features"]["booking"] = _b("feat_booking")
    cfg["features"]["documents"] = _b("feat_documents")
    cfg["features"]["referrals"] = _b("feat_referrals")
    cfg["features"]["payments"] = _b("feat_payments")

    save_config(cfg)
    return redirect("/admin/config")
