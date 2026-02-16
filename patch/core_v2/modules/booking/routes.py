import uuid, urllib.parse
from flask import Blueprint, render_template, request, redirect, url_for, current_app
from ...services import db as dbs

bp = Blueprint("booking", __name__, url_prefix="/book")

def _id():
    return uuid.uuid4().hex[:10]

def _wa_link(phone: str, message: str):
    p = (phone or "").replace("+","").replace(" ","")
    if not p:
        return ""
    return "https://wa.me/" + p + "?text=" + urllib.parse.quote(message)

@bp.get("")
def admin_list():
    settings = current_app.config.get("SETTINGS", {})
    status = (request.args.get("status") or "").strip()
    rows = dbs.list_bookings(200, status=status if status else None)
    return render_template("bookings_list.html", settings=settings, rows=rows, status=status)

@bp.route("/new", methods=["GET","POST"])
def public_new():
    settings = current_app.config.get("SETTINGS", {})
    currency = settings.get("currency","KES")
    biz = (settings.get("business_defaults") or {})
    business_name = biz.get("business_name","Your Business")
    owner_whatsapp = biz.get("phone_whatsapp","")

    default_services = (settings.get("booking") or {}).get("services") or [
        "Consultation",
        "Service booking",
        "Repair / install",
        "Delivery"
    ]

    if request.method == "POST":
        service = request.form.get("service_name","").strip() or "Service booking"
        cname = request.form.get("customer_name","").strip()
        cphone = request.form.get("customer_phone","").strip()
        pdate = request.form.get("preferred_date","").strip()
        ptime = request.form.get("preferred_time","").strip()
        notes = request.form.get("notes","").strip()

        if not cname or not cphone or not pdate or not ptime:
            return render_template("booking_new.html", settings=settings, business_name=business_name, services=default_services,
                                   error="Please fill name, phone, date and time.", owner_whatsapp=owner_whatsapp)

        bid = _id()
        created = __import__("datetime").datetime.utcnow().isoformat() + "Z"

        public_base = (settings.get("public_base_url") or "").strip().rstrip("/")
        public_link = f"{public_base}/book/{bid}" if public_base else f"http://127.0.0.1:5800/book/{bid}"

        msg = f"New booking request: {business_name}\nService: {service}\nCustomer: {cname} ({cphone})\nWhen: {pdate} {ptime}\nNotes: {notes}\nRef: {public_link}"
        share = _wa_link(owner_whatsapp, msg)

        dbs.insert_booking({
            "id": bid,
            "created_at_utc": created,
            "updated_at_utc": created,
            "status": "pending",
            "business_name": business_name,
            "service_name": service,
            "customer_name": cname,
            "customer_phone": cphone,
            "preferred_date": pdate,
            "preferred_time": ptime,
            "notes": notes,
            "wa_share_link": share
        })

        return redirect(url_for("booking.public_view", booking_id=bid))

    return render_template("booking_new.html", settings=settings, business_name=business_name, services=default_services,
                           error=None, owner_whatsapp=owner_whatsapp)

@bp.route("/<booking_id>", methods=["GET","POST"])
def public_view(booking_id: str):
    settings = current_app.config.get("SETTINGS", {})
    row = dbs.get_booking(booking_id)
    if not row:
        return "Not Found", 404

    # Admin status update (simple): if you know the link, you can update.
    if request.method == "POST":
        new_status = (request.form.get("status") or "").strip()
        if new_status in ("pending","confirmed","done","canceled"):
            dbs.update_booking_status(booking_id, new_status)
            row = dbs.get_booking(booking_id) or row

    return render_template("booking_view.html", settings=settings, row=row)
