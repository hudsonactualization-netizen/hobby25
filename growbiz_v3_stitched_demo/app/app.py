#!/usr/bin/env python3
"""
GrowBiz Control Panel v3 (All-in-One) — Cloud + Security Edition
Adds:
- Admin password gate (/admin, exports, registry upload, token generation)
- Production server readiness (gunicorn compatible)
- PORT env support (Render/Koyeb)
"""
from __future__ import annotations
import json, sqlite3, re, os
from pathlib import Path
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, jsonify, send_file, abort, session
import openpyxl

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "control_panel.db"
CONFIG_PATH = ROOT / "config.json"
EXPORTS_DIR = ROOT / "exports"
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

INV_RE = re.compile(r"^INV-\d{4,}$", re.IGNORECASE)

app = Flask(__name__)
# IMPORTANT: set FLASK_SECRET_KEY in cloud env; fallback is okay only for local dev.
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or "dev-secret-change-me"

def now_utc():
    return datetime.utcnow().isoformat() + "Z"

def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = db()
    con.execute("""
      CREATE TABLE IF NOT EXISTS change_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        token TEXT NOT NULL,
        client_id TEXT NOT NULL,
        business_name TEXT NOT NULL,
        submitted_at_utc TEXT NOT NULL,
        channel TEXT NOT NULL,
        request_summary TEXT NOT NULL,
        details TEXT,
        asset_links TEXT,
        urgency TEXT,
        status TEXT NOT NULL DEFAULT 'new'
      )
    """)
    con.execute("""
      CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        token TEXT,
        client_id TEXT NOT NULL,
        invoice_id TEXT NOT NULL,
        amount_kes INTEGER NOT NULL,
        payment_type TEXT NOT NULL,
        method TEXT NOT NULL,
        reference TEXT,
        status TEXT NOT NULL DEFAULT 'pending',
        submitted_at_utc TEXT NOT NULL,
        confirmed_at_utc TEXT,
        notes TEXT
      )
    """)
    con.execute("""
      CREATE TABLE IF NOT EXISTS subscriptions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        client_id TEXT NOT NULL,
        plan TEXT NOT NULL,
        status TEXT NOT NULL,
        period TEXT NOT NULL,
        amount_kes INTEGER NOT NULL,
        started_at_utc TEXT NOT NULL,
        next_due_utc TEXT,
        last_paid_utc TEXT,
        notes TEXT
      )
    """)
    con.commit()
    con.close()

def load_config():
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    return {"registry_path":"", "clients":[]}

def save_config(cfg: dict):
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")

def registry_path() -> Path:
    cfg = load_config()
    p = (cfg.get("registry_path") or "").strip()
    if not p:
        return ROOT / "data" / "GrowBiz_v3_Registry.xlsx"
    return Path(p).expanduser().resolve()

def sheet_to_rows(wb, name: str) -> list[dict]:
    if name not in wb.sheetnames:
        return []
    ws = wb[name]
    headers = [c.value for c in ws[1]]
    out = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if all(v is None or str(v).strip()=="" for v in r):
            continue
        out.append({headers[i]: r[i] for i in range(len(headers))})
    return out

def read_registry():
    p = registry_path()
    if not p.exists():
        return {"ok": False, "path": str(p), "error": "Registry not found. Upload XLSX in Admin."}
    wb = openpyxl.load_workbook(p, data_only=True)
    return {
        "ok": True,
        "path": str(p),
        "Clients": sheet_to_rows(wb, "Clients"),
        "Sites": sheet_to_rows(wb, "Sites"),
        "Payments": sheet_to_rows(wb, "Payments"),
        "ChangeRequests": sheet_to_rows(wb, "ChangeRequests"),
    }

def get_client(token: str):
    cfg = load_config()
    for c in cfg.get("clients", []):
        if c.get("token") == token:
            return c
    return None

def normalize_whatsapp(v: str) -> str:
    if not v:
        return ""
    s = str(v).strip().replace(" ", "")
    if s.startswith("0"):
        s = "254" + s[1:]
    if s.startswith("254"):
        s = "+" + s
    if not s.startswith("+"):
        s = "+" + s
    return s

def validate_invoice(inv: str) -> bool:
    return bool(INV_RE.match((inv or "").strip()))

# ---------------- SECURITY (ADMIN PASSWORD GATE) ----------------
def admin_password() -> str:
    return (os.environ.get("ADMIN_PASSWORD") or "").strip()

def is_admin_authed() -> bool:
    return session.get("admin_authed") is True

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        pw = admin_password()
        # If ADMIN_PASSWORD is not set, we allow admin for LOCAL ONLY (safety: block if not local)
        if not pw:
            # Only allow if running on localhost requests
            if request.remote_addr not in ("127.0.0.1", "::1"):
                return "ADMIN_PASSWORD not set on server. Set it in environment variables.", 403
            return fn(*args, **kwargs)

        if is_admin_authed():
            return fn(*args, **kwargs)
        return redirect(url_for("admin_login", next=request.path))
    return wrapper

@app.route("/admin/login", methods=["GET","POST"])
def admin_login():
    pw = admin_password()
    if request.method == "POST":
        if not pw:
            return "ADMIN_PASSWORD not set. Set it in environment variables.", 403
        entered = (request.form.get("password") or "").strip()
        if entered == pw:
            session["admin_authed"] = True
            nxt = request.args.get("next") or "/admin"
            return redirect(nxt)
        return render_template("admin_login.html", error="Wrong password.")
    return render_template("admin_login.html")

@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))

@app.route("/")
def home():
    return redirect(url_for("admin"))

# ---------------- ADMIN ----------------
@app.route("/admin")
@admin_required
def admin():
    init_db()
    reg = read_registry()
    con = db()
    cr = con.execute("SELECT * FROM change_requests ORDER BY id DESC LIMIT 80").fetchall()
    pays = con.execute("SELECT * FROM payments ORDER BY id DESC LIMIT 80").fetchall()
    subs = con.execute("SELECT * FROM subscriptions ORDER BY id DESC LIMIT 80").fetchall()
    con.close()

    counts = {}
    if reg.get("ok"):
        clients = reg["Clients"]; sites = reg["Sites"]; payr = reg["Payments"]; chg = reg["ChangeRequests"]
        counts = {
            "clients_total": len(clients),
            "sites_total": len(sites),
            "registry_payments_total": len(payr),
            "registry_change_requests_total": len(chg),
        }
    return render_template("admin.html", reg=reg, counts=counts, cr=cr, pays=pays, subs=subs, cfg=load_config())

@app.route("/admin/upload_registry", methods=["POST"])
@admin_required
def upload_registry():
    if "file" not in request.files:
        return redirect(url_for("admin"))
    f = request.files["file"]
    if not f.filename.lower().endswith(".xlsx"):
        return redirect(url_for("admin"))
    dest = ROOT / "data" / "GrowBiz_v3_Registry.xlsx"
    f.save(dest)
    cfg = load_config()
    cfg["registry_path"] = str(dest)
    save_config(cfg)
    return redirect(url_for("admin"))

@app.route("/admin/add_client_token", methods=["POST"])
@admin_required
def add_client_token():
    client_id = (request.form.get("client_id") or "").strip()
    business_name = (request.form.get("business_name") or "").strip()
    whatsapp = (request.form.get("contact_whatsapp") or "").strip()
    if not client_id or not business_name:
        return redirect(url_for("admin"))
    cfg = load_config()
    token = re.sub(r"[^A-Za-z0-9_\-]", "", __import__("secrets").token_urlsafe(16))
    clients = cfg.get("clients", [])
    found = False
    for c in clients:
        if c.get("client_id") == client_id:
            c.update({"business_name": business_name, "contact_whatsapp": whatsapp, "token": token})
            found = True
    if not found:
        clients.append({"client_id": client_id, "business_name": business_name, "contact_whatsapp": whatsapp, "token": token})
    cfg["clients"] = clients
    save_config(cfg)
    return redirect(url_for("admin"))

@app.route("/admin/export_client_json")
@admin_required
def export_client_json():
    client_id = (request.args.get("client_id") or "").strip()
    if not client_id:
        return abort(400)
    reg = read_registry()
    if not reg.get("ok"):
        return abort(400)
    clients = reg["Clients"]; sites = reg["Sites"]
    client = next((c for c in clients if str(c.get("client_id","")).strip()==client_id), None)
    if not client:
        return abort(404)
    site = next((s for s in sites if str(s.get("client_id","")).strip()==client_id), None)
    export = {
        "client_id": str(client.get("client_id","")).strip(),
        "business_name": (client.get("business_name") or "").strip(),
        "city": (client.get("city") or "").strip(),
        "whatsapp_e164": normalize_whatsapp((client.get("whatsapp_e164") or "").strip()),
        "email": (client.get("email") or "").strip(),
        "package_tier": (client.get("package_tier") or "").strip(),
        "mode": (client.get("mode") or "client-owned").strip(),
        "tagline": "",
        "about": "",
        "services": [],
        "hours": "",
        "address": "",
        "map_link": "",
        "facebook": "",
        "instagram": "",
        "tiktok": "",
        "seo_description": "",
        "seo_keywords": ""
    }
    if site:
        export["site_id"] = str(site.get("site_id","")).strip()
        export["template"] = str(site.get("template","")).strip() or "biz-onepage"
    out = EXPORTS_DIR / f"{client_id}_client_export.json"
    out.write_text(json.dumps(export, indent=2, ensure_ascii=False), encoding="utf-8")
    return send_file(out, as_attachment=True, download_name=out.name)

@app.route("/admin/set_cr_status", methods=["POST"])
@admin_required
def set_cr_status():
    rid = (request.form.get("id") or "").strip()
    status = (request.form.get("status") or "").strip()
    if not rid.isdigit():
        return redirect(url_for("admin"))
    if status not in ("new","in_scope","quoted","approved","in_progress","done","rejected"):
        status = "new"
    con = db()
    con.execute("UPDATE change_requests SET status=? WHERE id=?", (status, int(rid)))
    con.commit(); con.close()
    return redirect(url_for("admin"))

@app.route("/admin/confirm_payment", methods=["POST"])
@admin_required
def confirm_payment():
    rid = (request.form.get("id") or "").strip()
    if not rid.isdigit():
        return redirect(url_for("admin"))
    con = db()
    con.execute("UPDATE payments SET status='paid', confirmed_at_utc=? WHERE id=?", (now_utc(), int(rid)))
    con.commit(); con.close()
    return redirect(url_for("admin"))

@app.route("/admin/reject_payment", methods=["POST"])
@admin_required
def reject_payment():
    rid = (request.form.get("id") or "").strip()
    if not rid.isdigit():
        return redirect(url_for("admin"))
    con = db()
    con.execute("UPDATE payments SET status='rejected', confirmed_at_utc=? WHERE id=?", (now_utc(), int(rid)))
    con.commit(); con.close()
    return redirect(url_for("admin"))

@app.route("/admin/add_subscription", methods=["POST"])
@admin_required
def add_subscription():
    client_id = (request.form.get("client_id") or "").strip()
    plan = (request.form.get("plan") or "Starter Care").strip()
    period = (request.form.get("period") or "monthly").strip()
    amount = (request.form.get("amount_kes") or "0").strip()
    status = (request.form.get("status") or "active").strip()
    next_due = (request.form.get("next_due_utc") or "").strip()
    notes = (request.form.get("notes") or "").strip()
    if not client_id:
        return redirect(url_for("admin"))
    if not amount.isdigit():
        amount = "0"
    con = db()
    con.execute("""
      INSERT INTO subscriptions (client_id, plan, status, period, amount_kes, started_at_utc, next_due_utc, last_paid_utc, notes)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (client_id, plan, status, period, int(amount), now_utc(), next_due or None, None, notes))
    con.commit(); con.close()
    return redirect(url_for("admin"))

@app.route("/admin/export_change_requests_csv")
@admin_required
def export_change_requests_csv():
    con = db()
    rows = con.execute("SELECT * FROM change_requests ORDER BY id DESC").fetchall()
    con.close()
    import csv
    path = EXPORTS_DIR / "change_requests_export.csv"
    cols = ["id","client_id","business_name","submitted_at_utc","channel","urgency","status","request_summary","details","asset_links"]
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(cols)
        for r in rows:
            w.writerow([r[c] for c in cols])
    return send_file(path, as_attachment=True, download_name=path.name)

@app.route("/admin/export_payments_csv")
@admin_required
def export_payments_csv():
    con = db()
    rows = con.execute("SELECT * FROM payments ORDER BY id DESC").fetchall()
    con.close()
    import csv
    path = EXPORTS_DIR / "payments_export.csv"
    cols = ["id","client_id","invoice_id","amount_kes","payment_type","method","reference","status","submitted_at_utc","confirmed_at_utc","notes"]
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(cols)
        for r in rows:
            w.writerow([r[c] for c in cols])
    return send_file(path, as_attachment=True, download_name=path.name)

@app.route("/admin/export_subscriptions_csv")
@admin_required
def export_subscriptions_csv():
    con = db()
    rows = con.execute("SELECT * FROM subscriptions ORDER BY id DESC").fetchall()
    con.close()
    import csv
    path = EXPORTS_DIR / "subscriptions_export.csv"
    cols = ["id","client_id","plan","status","period","amount_kes","started_at_utc","next_due_utc","last_paid_utc","notes"]
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(cols)
        for r in rows:
            w.writerow([r[c] for c in cols])
    return send_file(path, as_attachment=True, download_name=path.name)

# ---------------- CLIENT: CHANGE REQUESTS ----------------
@app.route("/c/<token>", methods=["GET","POST"])
def client_change_request(token: str):
    init_db()
    client = get_client(token)
    if not client:
        abort(404)

    if request.method == "POST":
        summary = (request.form.get("request_summary") or "").strip()
        details = (request.form.get("details") or "").strip()
        asset_links = (request.form.get("asset_links") or "").strip()
        urgency = (request.form.get("urgency") or "normal").strip()
        channel = "portal"

        if len(summary) < 5:
            return render_template("client_change.html", client=client, error="Please describe the request (at least 5 characters).")

        con = db()
        con.execute("""
          INSERT INTO change_requests (token, client_id, business_name, submitted_at_utc, channel, request_summary, details, asset_links, urgency)
          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (token, client["client_id"], client["business_name"], now_utc(), channel, summary, details, asset_links, urgency))
        con.commit(); con.close()
        return render_template("client_change.html", client=client, success=True)
    return render_template("client_change.html", client=client)

# ---------------- CLIENT: PAYMENTS ----------------
@app.route("/p/<token>", methods=["GET","POST"])
def client_payment(token: str):
    init_db()
    client = get_client(token)
    if not client:
        abort(404)

    if request.method == "POST":
        invoice_id = (request.form.get("invoice_id") or "").strip().upper()
        amount_kes = (request.form.get("amount_kes") or "").strip()
        payment_type = (request.form.get("payment_type") or "deposit").strip().lower()
        method = (request.form.get("method") or "mpesa").strip().lower()
        reference = (request.form.get("reference") or "").strip()
        notes = (request.form.get("notes") or "").strip()

        if not validate_invoice(invoice_id):
            return render_template("client_pay.html", client=client, error="Invoice number must look like INV-0001.")
        if not amount_kes.isdigit() or int(amount_kes) <= 0:
            return render_template("client_pay.html", client=client, error="Enter a valid amount in KES.")
        if payment_type not in ("deposit","balance","maintenance","other"):
            payment_type = "other"

        con = db()
        dup = con.execute("""
          SELECT id FROM payments
          WHERE client_id=? AND invoice_id=? AND amount_kes=? AND COALESCE(reference,'')=COALESCE(?, '')
          LIMIT 1
        """, (client["client_id"], invoice_id, int(amount_kes), reference)).fetchone()
        if dup:
            con.close()
            return render_template("client_pay.html", client=client, success=True, message="We already received this entry. ✅")

        con.execute("""
          INSERT INTO payments (token, client_id, invoice_id, amount_kes, payment_type, method, reference, status, submitted_at_utc, notes)
          VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', ?, ?)
        """, (token, client["client_id"], invoice_id, int(amount_kes), payment_type, method, reference, now_utc(), notes))
        con.commit(); con.close()
        return render_template("client_pay.html", client=client, success=True, message="Submitted ✅ We will confirm shortly.")

    return render_template("client_pay.html", client=client)

@app.route("/api/health")
def health():
    return jsonify({"ok": True, "server_time": now_utc()})

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", "5700"))
    app.run(host="0.0.0.0", port=port, debug=False)
