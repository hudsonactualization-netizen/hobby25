#!/usr/bin/env python3
from __future__ import annotations
import json, sqlite3, re, os
from pathlib import Path
from datetime import datetime, timedelta
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, jsonify, send_file, abort, session
import openpyxl
from werkzeug.security import check_password_hash, generate_password_hash

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "control_panel.db"
CONFIG_PATH = ROOT / "config.json"
EXPORTS_DIR = ROOT / "exports"
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

INV_RE = re.compile(r"^INV-\d{4,}$", re.IGNORECASE)

SLA_TRIAGE_HOURS = int(os.environ.get("GB_SLA_TRIAGE_HOURS", "24"))
SLA_QUOTE_HOURS  = int(os.environ.get("GB_SLA_QUOTE_HOURS", "48"))
SLA_DELIVERY_DAYS = int(os.environ.get("GB_SLA_DELIVERY_DAYS", "3"))
WORKFLOW = ["new","triage","quoted","approved","in_progress","delivered","closed"]

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or "dev-secret-change-me"

def now_utc_dt():
    return datetime.utcnow()

def now_utc():
    return now_utc_dt().isoformat() + "Z"

def add_hours(ts: datetime, hours: int) -> str:
    return (ts + timedelta(hours=hours)).isoformat() + "Z"

def add_days(ts: datetime, days: int) -> str:
    return (ts + timedelta(days=days)).isoformat() + "Z"

def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def table_columns(con: sqlite3.Connection, table: str) -> set[str]:
    rows = con.execute(f"PRAGMA table_info({table})").fetchall()
    return set(r[1] for r in rows)

def ensure_columns(con: sqlite3.Connection, table: str, columns_sql: list[str]):
    cols = table_columns(con, table)
    for stmt in columns_sql:
        name = stmt.split()[2]
        if name not in cols:
            con.execute(f"ALTER TABLE {table} {stmt}")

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
    con.execute("""
      CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('admin','staff')),
        is_active INTEGER NOT NULL DEFAULT 1,
        created_at_utc TEXT NOT NULL
      )
    """)
    ensure_columns(con, "change_requests", [
        "ADD COLUMN status_updated_at_utc TEXT",
        "ADD COLUMN due_at_utc TEXT",
        "ADD COLUMN assigned_to TEXT",
        "ADD COLUMN internal_notes TEXT",
    ])
    con.execute("""
      CREATE TABLE IF NOT EXISTS audit_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at_utc TEXT NOT NULL,
        actor_user_id INTEGER,
        actor_email TEXT,
        action TEXT NOT NULL,
        entity_type TEXT,
        entity_id INTEGER,
        details TEXT
      )
    """)
    con.commit(); con.close()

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

def sheet_to_rows(wb, name: str):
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

def current_user():
    uid = session.get("user_id")
    if not uid:
        return None
    con = db()
    u = con.execute("SELECT id,email,role,is_active,created_at_utc FROM users WHERE id=?", (uid,)).fetchone()
    con.close()
    if not u or not u["is_active"]:
        session.pop("user_id", None)
        return None
    return u

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user():
            return redirect(url_for("login", next=request.path))
        return fn(*args, **kwargs)
    return wrapper

def role_required(*roles):
    def deco(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            u = current_user()
            if not u:
                return redirect(url_for("login", next=request.path))
            if u["role"] not in roles:
                return "Forbidden (role)", 403
            return fn(*args, **kwargs)
        return wrapper
    return deco

def audit(action: str, entity_type: str|None=None, entity_id: int|None=None, details: str|None=None):
    u = current_user()
    actor_user_id = int(u["id"]) if u else None
    actor_email = (u["email"] if u else None)
    con = db()
    con.execute("""
      INSERT INTO audit_log (created_at_utc, actor_user_id, actor_email, action, entity_type, entity_id, details)
      VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (now_utc(), actor_user_id, actor_email, action, entity_type, entity_id, details))
    con.commit(); con.close()

@app.route("/login", methods=["GET","POST"])
def login():
    init_db()
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        pw = request.form.get("password") or ""
        con = db()
        row = con.execute("SELECT id,email,password_hash,is_active FROM users WHERE email=?", (email,)).fetchone()
        con.close()
        if not row or not row["is_active"] or not check_password_hash(row["password_hash"], pw):
            return render_template("login.html", error="Invalid login.")
        session["user_id"] = int(row["id"])
        audit("login", "user", int(row["id"]), f"email={row['email']}")
        return redirect(request.args.get("next") or "/admin")
    return render_template("login.html")

@app.route("/logout")
def logout():
    try:
        audit("logout", "user", None, None)
    except Exception:
        pass
    session.clear()
    return redirect(url_for("login"))

def compute_due_for_status(status: str, base: datetime) -> str|None:
    s = (status or "new").strip().lower()
    if s == "new":
        return add_hours(base, SLA_TRIAGE_HOURS)
    if s == "triage":
        return add_hours(base, SLA_QUOTE_HOURS)
    if s in ("quoted","approved","in_progress"):
        return add_days(base, SLA_DELIVERY_DAYS)
    return None

def is_overdue(due_at_utc: str|None, status: str) -> bool:
    if not due_at_utc:
        return False
    s = (status or "").lower()
    if s in ("delivered","closed"):
        return False
    try:
        due = datetime.fromisoformat(due_at_utc.replace("Z",""))
        return now_utc_dt() > due
    except Exception:
        return False

@app.route("/")
def home():
    return redirect(url_for("admin"))

@app.route("/admin")
@login_required
def admin():
    init_db()
    reg = read_registry()
    con = db()
    cr_rows = con.execute("SELECT * FROM change_requests ORDER BY id DESC LIMIT 200").fetchall()
    pays = con.execute("SELECT * FROM payments ORDER BY id DESC LIMIT 200").fetchall()
    subs = con.execute("SELECT * FROM subscriptions ORDER BY id DESC LIMIT 200").fetchall()
    con.close()

    cr = []
    for r in cr_rows:
        d = dict(r)
        d["is_overdue"] = is_overdue(d.get("due_at_utc"), d.get("status"))
        cr.append(d)

    counts = {}
    if reg.get("ok"):
        counts = {
            "clients_total": len(reg["Clients"]),
            "sites_total": len(reg["Sites"]),
            "registry_payments_total": len(reg["Payments"]),
            "registry_change_requests_total": len(reg["ChangeRequests"]),
        }
    return render_template("admin.html", reg=reg, counts=counts, cr=cr, pays=pays, subs=subs, cfg=load_config(), user=current_user())

@app.route("/admin/audit")
@login_required
def admin_audit():
    init_db()
    con = db()
    events = con.execute("SELECT * FROM audit_log ORDER BY id DESC LIMIT 500").fetchall()
    con.close()
    return render_template("admin_audit.html", events=events)

@app.route("/admin/cr/<int:cr_id>")
@login_required
def admin_cr_timeline(cr_id: int):
    init_db()
    con = db()
    req = con.execute("SELECT * FROM change_requests WHERE id=?", (cr_id,)).fetchone()
    if not req:
        con.close()
        abort(404)
    events = con.execute("SELECT * FROM audit_log WHERE entity_type='change_request' AND entity_id=? ORDER BY id DESC LIMIT 200", (cr_id,)).fetchall()
    con.close()
    d = dict(req)
    d["is_overdue"] = is_overdue(d.get("due_at_utc"), d.get("status"))
    return render_template("admin_cr_timeline.html", req=d, events=events)

@app.route("/admin/cr/update", methods=["POST"])
@login_required
def cr_update():
    init_db()
    rid = (request.form.get("id") or "").strip()
    status = (request.form.get("status") or "").strip().lower()
    assigned_to = (request.form.get("assigned_to") or "").strip()
    internal_notes = (request.form.get("internal_notes") or "").strip()
    if not rid.isdigit():
        return redirect(url_for("admin"))
    if status not in WORKFLOW:
        status = "new"

    due = compute_due_for_status(status, now_utc_dt())
    con = db()
    con.execute("""
      UPDATE change_requests
      SET status=?, status_updated_at_utc=?, due_at_utc=?, assigned_to=?, internal_notes=?
      WHERE id=?
    """, (status, now_utc(), due, assigned_to or None, internal_notes or None, int(rid)))
    con.commit(); con.close()

    audit("cr_update", "change_request", int(rid), f"status={status}, owner={assigned_to or ''}")
    return redirect(url_for("admin"))

@app.route("/admin/upload_registry", methods=["POST"])
@login_required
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
    audit("registry_upload", "registry", None, f"saved={dest.name}")
    return redirect(url_for("admin"))

@app.route("/admin/export_client_json")
@login_required
def export_client_json():
    client_id = (request.args.get("client_id") or "").strip()
    reg = read_registry()
    if not client_id or not reg.get("ok"):
        return abort(400)
    client = next((c for c in reg["Clients"] if str(c.get("client_id","")).strip()==client_id), None)
    if not client:
        return abort(404)
    site = next((s for s in reg["Sites"] if str(s.get("client_id") or "").strip()==client_id), None)
    export = {
        "client_id": str(client.get("client_id","")).strip(),
        "business_name": (client.get("business_name") or "").strip(),
        "city": (client.get("city") or "").strip(),
        "whatsapp_e164": normalize_whatsapp((client.get("whatsapp_e164") or "").strip()),
        "email": (client.get("email") or "").strip(),
        "package_tier": (client.get("package_tier") or "").strip(),
        "mode": (client.get("mode") or "client-owned").strip(),
        "template": (site.get("template") if site else "biz-onepage") or "biz-onepage",
        "tagline": "",
        "about": "",
        "services": [],
    }
    out = EXPORTS_DIR / f"{client_id}_client_export.json"
    out.write_text(json.dumps(export, indent=2, ensure_ascii=False), encoding="utf-8")
    audit("export_client_json", "client", None, f"client_id={client_id}")
    return send_file(out, as_attachment=True, download_name=out.name)

@app.route("/admin/export_change_requests_csv")
@login_required
def export_change_requests_csv():
    con = db()
    rows = con.execute("SELECT * FROM change_requests ORDER BY id DESC").fetchall()
    con.close()
    import csv
    path = EXPORTS_DIR / "change_requests_export.csv"
    cols = ["id","client_id","business_name","submitted_at_utc","channel","urgency","status","status_updated_at_utc","due_at_utc","assigned_to","internal_notes","request_summary","details","asset_links"]
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(cols)
        for r in rows:
            w.writerow([r[c] if c in r.keys() else "" for c in cols])
    audit("export_change_requests_csv", "change_request", None, f"rows={len(rows)}")
    return send_file(path, as_attachment=True, download_name=path.name)

@app.route("/admin/export_payments_csv")
@login_required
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
    audit("export_payments_csv", "payment", None, f"rows={len(rows)}")
    return send_file(path, as_attachment=True, download_name=path.name)

@app.route("/admin/users", methods=["GET","POST"])
@role_required("admin")
def admin_users():
    init_db()
    msg = None
    error = None
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        role = (request.form.get("role") or "staff").strip().lower()
        pw = (request.form.get("password") or "")
        if role not in ("admin","staff"):
            role = "staff"
        if len(pw) < 8:
            error = "Password must be at least 8 chars."
        elif not email:
            error = "Email required."
        else:
            con = db()
            ph = generate_password_hash(pw)
            try:
                con.execute("INSERT INTO users (email, password_hash, role, is_active, created_at_utc) VALUES (?,?,?,?,?)",
                            (email, ph, role, 1, now_utc()))
                con.commit()
                msg = f"Created user {email} ({role})"
                audit("user_create", "user", None, f"email={email}, role={role}")
            except sqlite3.IntegrityError:
                con.execute("UPDATE users SET password_hash=?, role=?, is_active=1 WHERE email=?",
                            (ph, role, email))
                con.commit()
                msg = f"Updated user {email} ({role})"
                audit("user_update", "user", None, f"email={email}, role={role}")
            finally:
                con.close()
    con = db()
    users = con.execute("SELECT id,email,role,is_active,created_at_utc FROM users ORDER BY id DESC").fetchall()
    con.close()
    return render_template("admin_users.html", users=users, msg=msg, error=error)

@app.route("/admin/users/disable", methods=["POST"])
@role_required("admin")
def user_disable():
    uid = (request.form.get("user_id") or "").strip()
    if not uid.isdigit():
        return redirect(url_for("admin_users"))
    con = db()
    u = con.execute("SELECT email FROM users WHERE id=?", (int(uid),)).fetchone()
    con.execute("UPDATE users SET is_active=0 WHERE id=?", (int(uid),))
    con.commit(); con.close()
    audit("user_disable", "user", int(uid), f"email={u['email'] if u else ''}")
    return redirect(url_for("admin_users"))

@app.route("/admin/users/enable", methods=["POST"])
@role_required("admin")
def user_enable():
    uid = (request.form.get("user_id") or "").strip()
    if not uid.isdigit():
        return redirect(url_for("admin_users"))
    con = db()
    u = con.execute("SELECT email FROM users WHERE id=?", (int(uid),)).fetchone()
    con.execute("UPDATE users SET is_active=1 WHERE id=?", (int(uid),))
    con.commit(); con.close()
    audit("user_enable", "user", int(uid), f"email={u['email'] if u else ''}")
    return redirect(url_for("admin_users"))

@app.route("/c/<token>", methods=["GET","POST"])
def client_change(token: str):
    init_db()
    client = get_client(token)
    if not client:
        abort(404)
    if request.method == "POST":
        summary = (request.form.get("request_summary") or "").strip()
        details = (request.form.get("details") or "").strip()
        asset_links = (request.form.get("asset_links") or "").strip()
        urgency = (request.form.get("urgency") or "normal").strip()
        if len(summary) < 5:
            return render_template("client_change.html", client=client, error="Describe request (min 5 chars).")
        due = compute_due_for_status("new", now_utc_dt())
        con = db()
        con.execute("""
          INSERT INTO change_requests (
            token, client_id, business_name, submitted_at_utc, channel,
            request_summary, details, asset_links, urgency,
            status, status_updated_at_utc, due_at_utc
          )
          VALUES (?, ?, ?, ?, 'portal', ?, ?, ?, ?, 'new', ?, ?)
        """, (token, client["client_id"], client["business_name"], now_utc(),
                summary, details, asset_links, urgency, now_utc(), due))
        new_id = con.execute("SELECT last_insert_rowid()").fetchone()[0]
        con.commit(); con.close()
        con2 = db()
        con2.execute("""
          INSERT INTO audit_log (created_at_utc, actor_user_id, actor_email, action, entity_type, entity_id, details)
          VALUES (?, NULL, NULL, 'client_change_submit', 'change_request', ?, ?)
        """, (now_utc(), int(new_id), f"client_id={client['client_id']}, urgency={urgency}"))
        con2.commit(); con2.close()
        return render_template("client_change.html", client=client, success=True)
    return render_template("client_change.html", client=client)

@app.route("/p/<token>", methods=["GET","POST"])
def client_pay(token: str):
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
            return render_template("client_pay.html", client=client, error="Invoice must look like INV-0001.")
        if not amount_kes.isdigit() or int(amount_kes) <= 0:
            return render_template("client_pay.html", client=client, error="Enter valid KES amount.")
        if payment_type not in ("deposit","balance","maintenance","other"):
            payment_type = "other"
        con = db()
        con.execute("""
          INSERT INTO payments (token, client_id, invoice_id, amount_kes, payment_type, method, reference, status, submitted_at_utc, notes)
          VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', ?, ?)
        """, (token, client["client_id"], invoice_id, int(amount_kes), payment_type, method, reference, now_utc(), notes))
        pay_id = con.execute("SELECT last_insert_rowid()").fetchone()[0]
        con.commit(); con.close()
        con2 = db()
        con2.execute("""
          INSERT INTO audit_log (created_at_utc, actor_user_id, actor_email, action, entity_type, entity_id, details)
          VALUES (?, NULL, NULL, 'client_payment_submit', 'payment', ?, ?)
        """, (now_utc(), int(pay_id), f"client_id={client['client_id']}, invoice={invoice_id}, kes={amount_kes}"))
        con2.commit(); con2.close()
        return render_template("client_pay.html", client=client, success=True, message="Submitted ✅")
    return render_template("client_pay.html", client=client)

@app.route("/api/health")
def health():
    return jsonify({"ok": True, "time": now_utc()})

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", "5700"))
    app.run(host="0.0.0.0", port=port, debug=False)
