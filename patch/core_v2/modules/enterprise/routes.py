from flask import Blueprint, request, redirect, render_template
from ..services.audit_policies import get_events, get_policies, set_policy, log_event

bp = Blueprint("enterprise", __name__)

@bp.get("/admin/audit_plus")
def audit_plus():
    events = get_events(200)
    return render_template("admin_audit_plus.html", events=events)

@bp.get("/admin/policies")
def policies_page():
    p = get_policies()
    return render_template("admin_policies.html", p=p)

@bp.post("/admin/policies")
def policies_save():
    allow_exports = "1" if request.form.get("allow_exports") == "1" else "0"
    allow_public_links = "1" if request.form.get("allow_public_links") == "1" else "0"
    mw_start = request.form.get("maintenance_window_start","02:00").strip() or "02:00"
    mw_end = request.form.get("maintenance_window_end","04:00").strip() or "04:00"

    set_policy("allow_exports", allow_exports)
    set_policy("allow_public_links", allow_public_links)
    set_policy("maintenance_window_start", mw_start)
    set_policy("maintenance_window_end", mw_end)

    log_event(actor="admin", action="update_policies", target="policies", meta={
        "allow_exports":allow_exports,
        "allow_public_links":allow_public_links,
        "maintenance_window_start":mw_start,
        "maintenance_window_end":mw_end
    })
    return redirect("/admin/policies")
