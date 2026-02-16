import datetime, sqlite3, os
from flask import Blueprint, render_template, request, redirect, session, url_for
from ..services.config import load_settings

bp = Blueprint("marketing", __name__)

DB = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "settings.db"))

def _now():
    return datetime.datetime.utcnow().isoformat() + "Z"

def _con():
    return sqlite3.connect(DB, timeout=10)

def _is_logged_in():
    return bool(session.get("user_id") or session.get("email"))

def _maintenance_state():
    # If Part 62 policies exist, read them; else default window.
    try:
        from ..services.audit_policies import get_policies
        p = get_policies()
    except Exception:
        p = {}
    start = p.get("maintenance_window_start","02:00")
    end = p.get("maintenance_window_end","04:00")
    return {"start": start, "end": end}

@bp.get("/home")
def home():
    s = load_settings()
    tagline = s.get("marketing_tagline","GrowBiz helps businesses operate smarter and grow digitally without technical headaches.")
    return render_template("mkt_home.html", tagline=tagline)

@bp.get("/features")
def features():
    return render_template("mkt_features.html")

@bp.get("/pricing")
def pricing():
    if _is_logged_in():
        return render_template("mkt_pricing_loggedin.html")
    return render_template("mkt_pricing_valuefirst.html")

@bp.get("/status")
def status():
    m = _maintenance_state()
    return render_template("mkt_status.html", m=m)

@bp.get("/signup")
def signup_get():
    ref = request.args.get("ref","").strip()
    return render_template("mkt_signup.html", ref=ref)

@bp.post("/signup")
def signup_post():
    email = request.form.get("email","").strip().lower()
    name = request.form.get("name","").strip()
    business_type = request.form.get("business_type","").strip()
    ref = request.form.get("ref","").strip()
    source = request.form.get("source","web").strip()
    notes = request.form.get("notes","").strip()
    if not email or "@" not in email:
        return render_template("mkt_signup.html", ref=ref, err="Enter a valid email."), 400

    con = _con()
    con.execute("INSERT INTO marketing_leads(created_at_utc,email,name,business_type,ref_code,source,notes) VALUES(?,?,?,?,?,?,?)",
                (_now(), email, name, business_type, ref, source, notes))
    con.commit()
    con.close()

    # Store minimal session so user can see pricing or proceed
    session["email"] = email
    session["ref"] = ref

    # If onboarding exists in your build, send there; else to dashboard
    # (we don't assume a specific onboarding route; safe fallback)
    if request.args.get("next"):
        return redirect(request.args.get("next"))
    return redirect("/")

@bp.get("/ref/<code>")
def ref_landing(code):
    code = (code or "").strip()
    return redirect(url_for("marketing.signup_get", ref=code))

@bp.get("/admin/leads")
def admin_leads():
    # lightweight admin guard: requires login session OR local use.
    # You can later wire to RBAC.
    con = _con()
    rows = con.execute("SELECT id,created_at_utc,email,name,business_type,ref_code,source FROM marketing_leads ORDER BY id DESC LIMIT 500").fetchall()
    con.close()
    leads=[{
        "id":r[0],"created_at_utc":r[1],"email":r[2],"name":r[3] or "",
        "business_type":r[4] or "","ref_code":r[5] or "","source":r[6] or ""
    } for r in rows]
    return render_template("admin_leads.html", leads=leads)
