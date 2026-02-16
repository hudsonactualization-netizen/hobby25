import hashlib
from flask import Blueprint, render_template, request, current_app
from ...services import db as dbs

bp = Blueprint("referral", __name__, url_prefix="")

def _ipua_hash(req):
    ip = (req.headers.get("CF-Connecting-IP") or req.headers.get("X-Forwarded-For") or req.remote_addr or "").split(",")[0].strip()
    ua = (req.headers.get("User-Agent") or "")[:200]
    return hashlib.sha256((ip + "|" + ua).encode("utf-8")).hexdigest()[:24]

@bp.get("/referrals")
def referrals_home():
    settings = current_app.config.get("SETTINGS", {})
    dbs.ensure_demo_referrer()
    user = dbs.get_user_by_email("demo@growbiz.local")
    wallet = dbs.wallet_get(user["email"])
    events = [e for e in dbs.list_referrals() if e.get("referrer_code")==user.get("referral_code")]
    return render_template("referrals_home.html", settings=settings, user=user, wallet=wallet, events=events)

@bp.route("/ref/<code>", methods=["GET","POST"])
def ref_landing(code: str):
    settings = current_app.config.get("SETTINGS", {})
    dbs.ensure_demo_referrer()
    ref = dbs.get_user_by_referral_code(code)
    if not ref:
        return render_template("ref_landing.html", settings=settings, ref=None, error="Invalid referral code."), 404

    ipua = _ipua_hash(request)

    if request.method == "POST":
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip().lower()

        if not email or "@" not in email:
            return render_template("ref_landing.html", settings=settings, ref=ref, error="Enter a valid email."), 400

        if dbs.referral_event_count(ipua_hash=ipua) >= 15:
            return render_template("ref_landing.html", settings=settings, ref=ref, error="Too many attempts. Try later."), 429

        existing = dbs.get_user_by_email(email)
        if existing:
            return render_template("ref_landing.html", settings=settings, ref=ref,
                                   ok="Account already exists. Thanks!", created=None), 200

        created = dbs.create_user(email=email, name=name, referred_by_code=code)

        reward = int(((settings.get("referral") or {}).get("reward_credits") or 2))
        dbs.wallet_add(ref["email"], reward)
        dbs.add_referral_event(referrer_code=code, referred_email=email, event_type="signup", ipua_hash=ipua,
                               detail=f"reward={reward}")

        return render_template("ref_landing.html", settings=settings, ref=ref, ok="Signup captured. Welcome!", created=created)

    return render_template("ref_landing.html", settings=settings, ref=ref, error=None)

@bp.get("/admin/referrals")
def admin_referrals():
    settings = current_app.config.get("SETTINGS", {})
    dbs.ensure_demo_referrer()
    rows = dbs.list_referrals()
    return render_template("admin_referrals.html", settings=settings, rows=rows)
