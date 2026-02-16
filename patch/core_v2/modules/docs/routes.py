
from __future__ import annotations
# Part 33 fresh build: PART33-20260213-1c0478ac
from flask import Blueprint, render_template, request, redirect, session, send_file
from io import BytesIO
import json

from ..services.settings_io import merge_defaults, read_settings
from ..services import db as dbs
from ..services.docs_db import create_document, get_document, list_documents
from ..services.pdf_render import render_document_pdf

bp = Blueprint("docs", __name__, url_prefix="")

def _email() -> str:
    return (session.get("email") or "").strip().lower()

def _require_login():
    if not _email():
        return False
    try:
        u = dbs.get_user(_email())
        return bool(u and u.get("status") == "active")
    except Exception:
        return True

def _db_path():
    try:
        return dbs.DB_PATH
    except Exception:
        import os
        return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "core_v2.db"))

@bp.get("/docs")
def docs_list():
    if not _require_login():
        return redirect("/login?next=/docs")
    settings = merge_defaults(read_settings())
    docs = list_documents(_db_path(), limit=50, created_by=_email())
    return render_template("docs_list.html", settings=settings, docs=docs, build_id="PART33-20260213-1c0478ac")

@bp.route("/docs/new", methods=["GET","POST"])
def docs_new():
    if not _require_login():
        return redirect("/login?next=/docs/new")
    settings = merge_defaults(read_settings())

    if request.method == "POST":
        doc_type = (request.form.get("doc_type") or "doc").strip()
        title = (request.form.get("title") or "Document").strip()
        client_name = (request.form.get("client_name") or "").strip()
        fields_text = (request.form.get("fields_json") or "").strip()
        body_text = (request.form.get("body_text") or "").strip()

        try:
            fields = json.loads(fields_text) if fields_text else {}
            if not isinstance(fields, dict):
                raise ValueError("fields_json must be an object")
        except Exception as e:
            return render_template("docs_new.html", settings=settings, error=f"Invalid fields JSON: {e}", build_id="PART33-20260213-1c0478ac"), 400

        doc = create_document(_db_path(), created_by=_email(), doc_type=doc_type, title=title, client_name=client_name, fields=fields, body_text=body_text)
        return redirect(f"/docs/{doc['doc_id']}")

    sample_fields = '{"amount":"KES 10,000","payment_terms":"Deposit 50%","delivery":"48 hours"}'
    sample_body = "Thank you for choosing our services. This document outlines the details and next steps."
    return render_template("docs_new.html", settings=settings, error=None, sample_fields=sample_fields, sample_body=sample_body, build_id="PART33-20260213-1c0478ac")

@bp.get("/docs/<doc_id>")
def docs_view(doc_id: str):
    if not _require_login():
        return redirect(f"/login?next=/docs/{doc_id}")
    settings = merge_defaults(read_settings())
    doc = get_document(_db_path(), doc_id)
    if not doc:
        return "Not Found", 404
    if (doc.get("created_by") or "") != _email():
        return "Forbidden", 403

    try:
        fields = json.loads(doc.get("fields_json") or "{}")
    except Exception:
        fields = {}
    return render_template("docs_view.html", settings=settings, doc=doc, fields=fields, build_id="PART33-20260213-1c0478ac")

@bp.get("/docs/<doc_id>/pdf")
def docs_pdf(doc_id: str):
    if not _require_login():
        return redirect(f"/login?next=/docs/{doc_id}/pdf")
    doc = get_document(_db_path(), doc_id)
    if not doc:
        return "Not Found", 404
    if (doc.get("created_by") or "") != _email():
        return "Forbidden", 403

    pdf_bytes = render_document_pdf(doc)
    bio = BytesIO(pdf_bytes)
    bio.seek(0)
    fn = (doc.get("title") or "document").strip().lower().replace(" ", "-") or "document"
    return send_file(bio, mimetype="application/pdf", as_attachment=True, download_name=f"{fn}.pdf")
