from __future__ import annotations
# Part 33 fresh build: PART33-20260213-1c0478ac
from typing import Any, Dict
from io import BytesIO

def render_document_pdf(doc: Dict[str, Any]) -> bytes:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4

    x = 48
    y = h - 60

    title = doc.get("title") or "Document"
    doc_type = (doc.get("doc_type") or "doc").upper()
    client = doc.get("client_name") or ""
    created = doc.get("created_at_utc") or ""

    c.setFont("Helvetica-Bold", 16)
    c.drawString(x, y, title[:80]); y -= 22

    c.setFont("Helvetica", 10)
    c.drawString(x, y, "Type: %s    ID: %s    Date: %s" % (doc_type, doc.get("doc_id",""), created)); y -= 14
    if client:
        c.drawString(x, y, "Client: %s" % client[:60]); y -= 14

    y -= 10
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x, y, "Details"); y -= 14

    import json
    try:
        fields = json.loads(doc.get("fields_json") or "{}")
    except Exception:
        fields = {}

    c.setFont("Helvetica", 10)
    for k, v in list(fields.items())[:25]:
        if y < 80:
            c.showPage(); y = h - 60; c.setFont("Helvetica", 10)
        c.drawString(x, y, ("%s: %s" % (k, v))[:110]); y -= 12

    y -= 8
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x, y, "Body"); y -= 14
    c.setFont("Helvetica", 10)

    body = (doc.get("body_text") or "").strip() or "(No body text.)"

    def wrap(text, width=110):
        words = text.split()
        line = ""
        out = []
        for w_ in words:
            if len(line) + 1 + len(w_) <= width:
                line = (line + " " + w_).strip()
            else:
                out.append(line); line = w_
        if line: out.append(line)
        return out

    for line in wrap(body, 110):
        if y < 80:
            c.showPage(); y = h - 60; c.setFont("Helvetica", 10)
        c.drawString(x, y, line); y -= 12

    c.showPage()
    c.save()
    return buf.getvalue()
