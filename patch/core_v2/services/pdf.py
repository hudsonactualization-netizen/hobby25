import os, json, math
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from datetime import datetime

def ensure_pdf_dir(pdf_dir: str):
    os.makedirs(pdf_dir, exist_ok=True)

def money(v):
    try:
        return f"{float(v):,.0f}"
    except Exception:
        return str(v)

def build_pdf(pdf_abs_path: str, *, doc_type: str, business_name: str, customer_name: str, items: list, currency: str, notes: str, invoice_id: str, created_at_utc: str, watermark: bool):
    ensure_pdf_dir(os.path.dirname(pdf_abs_path))
    c = canvas.Canvas(pdf_abs_path, pagesize=A4)
    w, h = A4

    # Header
    c.setFont("Helvetica-Bold", 16)
    c.drawString(20*mm, h-22*mm, business_name or "Business")
    c.setFont("Helvetica", 10)
    c.drawString(20*mm, h-28*mm, f"{'INVOICE' if doc_type=='invoice' else 'QUOTATION'}  •  ID: {invoice_id}")
    c.drawString(20*mm, h-33*mm, f"Date (UTC): {created_at_utc}")

    # Customer
    c.setFont("Helvetica-Bold", 11)
    c.drawString(20*mm, h-45*mm, "Bill To")
    c.setFont("Helvetica", 10)
    c.drawString(20*mm, h-51*mm, customer_name or "Customer")

    # Table headers
    y = h-65*mm
    c.setFont("Helvetica-Bold", 10)
    c.drawString(20*mm, y, "Item")
    c.drawString(120*mm, y, "Qty")
    c.drawString(140*mm, y, "Price")
    c.drawString(170*mm, y, "Total")
    c.line(20*mm, y-2*mm, 190*mm, y-2*mm)

    # Rows
    c.setFont("Helvetica", 10)
    y -= 8*mm
    subtotal = 0.0
    for it in items:
        name = (it.get("name") or "").strip()[:55]
        qty = float(it.get("qty") or 0)
        price = float(it.get("price") or 0)
        line_total = qty * price
        subtotal += line_total

        c.drawString(20*mm, y, name)
        c.drawRightString(132*mm, y, money(qty))
        c.drawRightString(162*mm, y, money(price))
        c.drawRightString(190*mm, y, money(line_total))
        y -= 7*mm
        if y < 40*mm:
            c.showPage()
            y = h-25*mm

    # Totals
    y -= 4*mm
    c.line(120*mm, y, 190*mm, y)
    y -= 8*mm
    c.setFont("Helvetica-Bold", 11)
    c.drawRightString(162*mm, y, "Subtotal:")
    c.drawRightString(190*mm, y, f"{currency} {money(subtotal)}")
    y -= 8*mm
    c.drawRightString(162*mm, y, "Total:")
    c.drawRightString(190*mm, y, f"{currency} {money(subtotal)}")

    # Notes
    if notes and notes.strip():
        y -= 14*mm
        c.setFont("Helvetica-Bold", 10)
        c.drawString(20*mm, y, "Notes")
        c.setFont("Helvetica", 10)
        y -= 6*mm
        for line in notes.strip().splitlines()[:6]:
            c.drawString(20*mm, y, line[:90])
            y -= 5*mm

    # Watermark
    if watermark:
        c.saveState()
        c.setFont("Helvetica-Bold", 52)
        c.setFillGray(0.85, 0.35)
        c.translate(w/2, h/2)
        c.rotate(30)
        c.drawCentredString(0, 0, "GROWBIZ FREE")
        c.restoreState()

    c.showPage()
    c.save()
    return subtotal
