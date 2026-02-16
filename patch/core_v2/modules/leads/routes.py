import uuid, csv, io, urllib.parse
from flask import Blueprint, render_template, request, redirect, url_for, current_app
from ...services import db as dbs

bp = Blueprint("leads", __name__, url_prefix="/leads")

def _id():
    return uuid.uuid4().hex[:10]

def _now():
    return __import__("datetime").datetime.utcnow().isoformat() + "Z"

def _wa_link(phone: str, message: str):
    p = (phone or "").replace("+","").replace(" ","")
    if not p:
        return ""
    return "https://wa.me/" + p + "?text=" + urllib.parse.quote(message)

def _build_outreach(settings: dict, lead: dict):
    biz = (settings.get("business_defaults") or {})
    app_name = settings.get("app_name","GrowBiz")
    offer = ((settings.get("leadgen") or {}).get("offer") or "GrowBiz helps businesses operate smarter and grow digitally without technical headaches.")
    hook = ((settings.get("leadgen") or {}).get("hook") or "Quick question — are you currently getting customers online consistently?")
    lead_name = (lead.get("name") or "").strip()
    business = (lead.get("business") or "").strip()
    category = (lead.get("category") or "").strip()
    location = (lead.get("location") or "").strip()

    line1 = f"Hi {lead_name}," if lead_name else "Hi,"
    line2 = hook
    line3 = f"I saw {business or 'your business'} {('in ' + location) if location else ''}{(' (' + category + ')') if category else ''}.".strip()
    line4 = offer
    line5 = "If you want, I can set up a modern website + WhatsApp order/booking + Google visibility (starter version) and show you results first."
    line6 = "Reply with: 1) Business name 2) Location 3) Main service/product 4) WhatsApp number"
    msg = "\n".join([l for l in [line1,line2,line3,line4,line5,line6] if l])
    return msg

@bp.get("")
def inbox():
    settings = current_app.config.get("SETTINGS", {})
    status = (request.args.get("status") or "").strip()
    rows = dbs.list_leads(500, status=status if status else None)
    return render_template("leads_list.html", settings=settings, rows=rows, status=status)

@bp.route("/new", methods=["GET","POST"])
def new_lead():
    settings = current_app.config.get("SETTINGS", {})
    if request.method == "POST":
        name = request.form.get("name","").strip()
        if not name:
            return render_template("lead_new.html", settings=settings, error="Name is required.")
        row = {
            "id": _id(),
            "created_at_utc": _now(),
            "updated_at_utc": _now(),
            "status": "new",
            "name": name,
            "phone": request.form.get("phone","").strip(),
            "whatsapp": request.form.get("whatsapp","").strip(),
            "email": request.form.get("email","").strip(),
            "business": request.form.get("business","").strip(),
            "category": request.form.get("category","").strip(),
            "location": request.form.get("location","").strip(),
            "pain_point": request.form.get("pain_point","").strip(),
            "notes": request.form.get("notes","").strip(),
            "last_outreach_utc": "",
            "last_outreach_channel": ""
        }
        dbs.insert_lead(row)
        return redirect(url_for("leads.view_lead", lead_id=row["id"]))
    return render_template("lead_new.html", settings=settings, error=None)

@bp.route("/<lead_id>", methods=["GET","POST"])
def view_lead(lead_id: str):
    settings = current_app.config.get("SETTINGS", {})
    row = dbs.get_lead(lead_id)
    if not row:
        return "Not Found", 404

    if request.method == "POST":
        new_status = (request.form.get("status") or "").strip()
        if new_status in ("new","contacted","warm","won","lost"):
            dbs.update_lead_status(lead_id, new_status)
            row = dbs.get_lead(lead_id) or row
    return render_template("lead_view.html", settings=settings, row=row)

@bp.get("/outreach/<lead_id>")
def outreach(lead_id: str):
    settings = current_app.config.get("SETTINGS", {})
    row = dbs.get_lead(lead_id)
    if not row:
        return "Not Found", 404
    msg = _build_outreach(settings, row)
    wa = row.get("whatsapp") or row.get("phone") or ""
    wa_link = _wa_link(wa, msg)
    return render_template("lead_outreach.html", settings=settings, row=row, message=msg, wa_link=wa_link)

@bp.post("/outreach/<lead_id>/mark")
def outreach_mark(lead_id: str):
    channel = (request.form.get("channel") or "whatsapp").strip()
    dbs.mark_outreach(lead_id, channel)
    return redirect(url_for("leads.view_lead", lead_id=lead_id))

@bp.route("/import", methods=["GET","POST"])
def import_csv():
    settings = current_app.config.get("SETTINGS", {})
    if request.method == "POST":
        f = request.files.get("file")
        if not f:
            return render_template("leads_import.html", settings=settings, error="Choose a CSV file.")
        raw = f.read().decode("utf-8", errors="ignore")
        rdr = csv.DictReader(io.StringIO(raw))
        count = 0
        for r in rdr:
            name = (r.get("name") or r.get("Name") or "").strip()
            if not name:
                continue
            row = {
                "id": _id(),
                "created_at_utc": _now(),
                "updated_at_utc": _now(),
                "status": "new",
                "name": name,
                "phone": (r.get("phone") or r.get("Phone") or "").strip(),
                "whatsapp": (r.get("whatsapp") or r.get("WhatsApp") or "").strip(),
                "email": (r.get("email") or r.get("Email") or "").strip(),
                "business": (r.get("business") or r.get("Business") or "").strip(),
                "category": (r.get("category") or r.get("Category") or "").strip(),
                "location": (r.get("location") or r.get("Location") or "").strip(),
                "pain_point": (r.get("pain_point") or r.get("Pain") or "").strip(),
                "notes": (r.get("notes") or r.get("Notes") or "").strip(),
                "last_outreach_utc": "",
                "last_outreach_channel": ""
            }
            dbs.insert_lead(row)
            count += 1
            if count > 1000:
                break
        return render_template("leads_import.html", settings=settings, error=None, ok=f"Imported {count} leads.")
    return render_template("leads_import.html", settings=settings, error=None, ok=None)
