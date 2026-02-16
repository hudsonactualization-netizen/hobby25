import os, json, uuid
from flask import Blueprint, render_template, request, redirect, url_for, send_file, current_app
from ...services import db as dbs
from ...services.pdf import build_pdf

bp = Blueprint("invoices", __name__, url_prefix="/invoices")

def _slug_id():
    return uuid.uuid4().hex[:10]

def _abs(rel_path: str) -> str:
    base = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    return os.path.abspath(os.path.join(base, rel_path))

@bp.get("")
def list_page():
    settings = current_app.config.get("SETTINGS", {})
    rows = dbs.list_invoices(100)
    return render_template("invoices_list.html", settings=settings, rows=rows)

@bp.route("/new", methods=["GET","POST"])
def new_invoice():
    settings = current_app.config.get("SETTINGS", {})
    currency = settings.get("currency","KES")
    biz_defaults = (settings.get("business_defaults") or {})
    watermark = bool((settings.get("billing") or {}).get("free_watermark_enabled", True))

    if request.method == "POST":
        doc_type = request.form.get("doc_type","invoice").strip()
        business_name = request.form.get("business_name","").strip() or biz_defaults.get("business_name","Your Business")
        whatsapp = request.form.get("whatsapp","").strip() or biz_defaults.get("phone_whatsapp","")
        customer_name = request.form.get("customer_name","").strip()
        customer_phone = request.form.get("customer_phone","").strip()
        notes = request.form.get("notes","").strip()

        # Items: up to 8
        items = []
        for i in range(1, 9):
            name = request.form.get(f"item_{i}_name","").strip()
            if not name:
                continue
            qty = request.form.get(f"item_{i}_qty","1").strip()
            price = request.form.get(f"item_{i}_price","0").strip()
            try:
                qtyv = float(qty)
            except Exception:
                qtyv = 1.0
            try:
                pricev = float(price)
            except Exception:
                pricev = 0.0
            items.append({"name": name, "qty": qtyv, "price": pricev})

        if not items:
            return render_template("invoice_new.html", settings=settings, currency=currency, error="Add at least one item.", watermark=watermark)

        inv_id = _slug_id()
        created = __import__("datetime").datetime.utcnow().isoformat() + "Z"
        pdf_rel = f"data/pdfs/{inv_id}.pdf"
        pdf_abs = _abs(pdf_rel)

        subtotal = build_pdf(
            pdf_abs_path=pdf_abs,
            doc_type="invoice" if doc_type!="quote" else "quote",
            business_name=business_name,
            customer_name=customer_name,
            items=items,
            currency=currency,
            notes=notes,
            invoice_id=inv_id,
            created_at_utc=created,
            watermark=watermark
        )

        row = {
            "id": inv_id,
            "created_at_utc": created,
            "doc_type": "invoice" if doc_type!="quote" else "quote",
            "business_name": business_name,
            "whatsapp": whatsapp,
            "customer_name": customer_name,
            "customer_phone": customer_phone,
            "items_json": json.dumps(items),
            "subtotal": float(subtotal),
            "total": float(subtotal),
            "notes": notes,
            "pdf_relpath": pdf_rel,
            "watermark_enabled": 1 if watermark else 0
        }
        dbs.insert_invoice(row)
        return redirect(url_for("invoices.view_invoice", invoice_id=inv_id))

    return render_template("invoice_new.html", settings=settings, currency=currency, error=None, watermark=watermark)

@bp.get("/<invoice_id>")
def view_invoice(invoice_id: str):
    settings = current_app.config.get("SETTINGS", {})
    row = dbs.get_invoice(invoice_id)
    if not row:
        return "Not Found", 404
    items = []
    try:
        items = json.loads(row.get("items_json") or "[]")
    except Exception:
        items = []
    # link base for WhatsApp
    base = (settings.get("public_base_url") or "").strip().rstrip("/")
    if base:
        link = f"{base}/invoices/{invoice_id}"
    else:
        link = f"http://127.0.0.1:5800/invoices/{invoice_id}"
    wa = (row.get("whatsapp") or "").replace("+","").replace(" ","")
    wa_link = ""
    if wa:
        import urllib.parse
        msg = f"{row.get('doc_type','invoice').upper()} {invoice_id} from {row.get('business_name','')}: {link}"
        wa_link = "https://wa.me/" + wa + "?text=" + urllib.parse.quote(msg)

    return render_template("invoice_view.html", settings=settings, row=row, items=items, public_link=link, wa_link=wa_link)

@bp.get("/<invoice_id>/pdf")
def download_pdf(invoice_id: str):
    row = dbs.get_invoice(invoice_id)
    if not row:
        return "Not Found", 404
    pdf_abs = _abs(row["pdf_relpath"])
    if not os.path.exists(pdf_abs):
        return "PDF missing", 404
    return send_file(pdf_abs, as_attachment=True, download_name=f"{invoice_id}.pdf")
