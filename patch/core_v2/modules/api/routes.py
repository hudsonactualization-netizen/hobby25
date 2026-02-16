from __future__ import annotations
# Part 35 fresh build: PART35-20260213-767cb476
from flask import Blueprint, request, jsonify, session, redirect, render_template
import json

from ..services.settings_io import merge_defaults, read_settings
from ..services import db as dbs
from ..services.api_keys import create_key, list_keys, revoke_key, verify_key
from ..services.webhooks_store import store_webhook

bp_api = Blueprint("api_v1", __name__, url_prefix="/api/v1")
bp_webhooks = Blueprint("webhooks", __name__, url_prefix="/webhooks")
bp_admin = Blueprint("admin_api_keys", __name__, url_prefix="/admin")

def _db_path():
    try:
        return dbs.DB_PATH
    except Exception:
        import os
        return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "core_v2.db"))

def _email() -> str:
    return (session.get("email") or "").strip().lower()

def _role() -> str:
    try:
        u = dbs.get_user(_email())
        return (u.get("role") or "user") if u else "user"
    except Exception:
        return "user"

def _require_login_admin():
    if not _email():
        return False
    return _role() == "admin"

def _require_api_key():
    raw = request.headers.get("X-API-Key","").strip()
    ok = False
    try:
        ok = verify_key(_db_path(), raw)
    except Exception:
        ok = False
    return ok

@bp_api.get("/health")
def api_health():
    if not _require_api_key():
        return jsonify({"ok": False, "error":"unauthorized"}), 401
    return jsonify({"ok": True, "build":"PART35-20260213-767cb476"})

@bp_api.get("/me")
def api_me():
    if not _require_api_key():
        return jsonify({"ok": False, "error":"unauthorized"}), 401
    return jsonify({"ok": True, "user": {"email": _email() or None}, "role": _role()})

@bp_api.post("/events")
def api_log_event():
    if not _require_api_key():
        return jsonify({"ok": False, "error":"unauthorized"}), 401
    payload = request.get_json(silent=True) or {}
    event_type = (payload.get("event_type") or "external_event").strip()
    meta = payload.get("meta") or {}
    # If Part 34 analytics exists, log. Otherwise just ack.
    try:
        from ..services.analytics_engine import log_event
        eid = log_event(_db_path(), event_type=event_type, actor_email=_email(), actor_role=_role(), object_type="api", object_id="events", meta={"external": True, **(meta if isinstance(meta, dict) else {})})
    except Exception:
        eid = None
    return jsonify({"ok": True, "event_id": eid})

@bp_api.post("/docs")
def api_create_doc():
    if not _require_api_key():
        return jsonify({"ok": False, "error":"unauthorized"}), 401
    payload = request.get_json(silent=True) or {}
    title = (payload.get("title") or "Document").strip()
    doc_type = (payload.get("doc_type") or "doc").strip()
    client_name = (payload.get("client_name") or "").strip()
    fields = payload.get("fields") or {}
    body_text = (payload.get("body_text") or "").strip()
    if not isinstance(fields, dict):
        return jsonify({"ok": False, "error":"fields must be object"}), 400

    # Uses Part 33 docs_db if installed; otherwise returns a clear message.
    try:
        from ..services.docs_db import create_document
        doc = create_document(_db_path(), created_by=_email() or "api", doc_type=doc_type, title=title, client_name=client_name, fields=fields, body_text=body_text)
        doc_id = doc.get("doc_id")
        # optional analytics
        try:
            from ..services.analytics_engine import log_event
            log_event(_db_path(), "doc_created_api", actor_email=_email(), actor_role=_role(), object_type="document", object_id=str(doc_id), meta={"title": title})
        except Exception:
            pass
        return jsonify({"ok": True, "doc_id": doc_id, "doc": doc})
    except Exception as e:
        return jsonify({"ok": False, "error":"docs module not installed or failed", "detail": str(e)}), 500

@bp_webhooks.post("/inbound")
def webhook_inbound():
    # no auth by default (for simple integrations). You can add a shared secret later.
    body = request.get_json(silent=True)
    if body is None:
        body = {"raw": (request.data or b"").decode("utf-8","ignore")}
    source = request.args.get("source","").strip() or request.headers.get("User-Agent","").split(" ")[0]
    event_type = request.args.get("type","").strip() or "inbound_webhook"
    headers = {k:v for k,v in request.headers.items()}
    wid = store_webhook(_db_path(), source=source, event_type=event_type, headers=headers, body=body)
    try:
        from ..services.analytics_engine import log_event
        log_event(_db_path(), "webhook_inbound", actor_email="", actor_role="external", object_type="webhook", object_id=wid, meta={"source": source, "type": event_type})
    except Exception:
        pass
    return jsonify({"ok": True, "webhook_id": wid}), 201

@bp_admin.route("/api-keys", methods=["GET","POST"])
def admin_api_keys():
    if not _require_login_admin():
        return redirect("/login?next=/admin/api-keys")
    settings = merge_defaults(read_settings())
    created = None
    if request.method == "POST":
        action = (request.form.get("action") or "").strip()
        if action == "create":
            label = (request.form.get("label") or "API Key").strip()
            created = create_key(_db_path(), created_by=_email(), label=label)
        elif action == "revoke":
            kid = (request.form.get("key_id") or "").strip()
            if kid:
                revoke_key(_db_path(), kid)
    keys = list_keys(_db_path(), limit=100)
    return render_template("admin_api_keys.html", settings=settings, keys=keys, created=created, build_id="PART35-20260213-767cb476")
