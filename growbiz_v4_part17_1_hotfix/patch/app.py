#!/usr/bin/env python3
from __future__ import annotations
import json, sqlite3, re, os
from pathlib import Path
from datetime import datetime, timedelta
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, jsonify, send_file, abort, session
import openpyxl
from werkzeug.security import check_password_hash

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "control_panel.db"
CONFIG_PATH = ROOT / "config.json"

INV_RE = re.compile(r"^INV-\d{4,}$", re.IGNORECASE)

DEFAULT_PLANS = [
    {"name":"Starter", "period":"month", "amount_kes":5000},
    {"name":"Growth",  "period":"month", "amount_kes":12000},
    {"name":"Pro",     "period":"month", "amount_kes":25000},
]

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or "dev-secret-change-me"

def now_utc_dt():
    return datetime.utcnow()

def now_utc():
    return now_utc_dt().isoformat() + "Z"

def add_months(dt: datetime, months: int) -> datetime:
    y = dt.year + (dt.month - 1 + months) // 12
    m = (dt.month - 1 + months) % 12 + 1
    d = min(dt.day, 28)
    return dt.replace(year=y, month=m, day=d)

def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = db()
    con.execute("""
      CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'admin',
        is_active INTEGER NOT NULL DEFAULT 1,
        created_at_utc TEXT NOT NULL
      )
    """)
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
        client_id TEXT NOT NULL UNIQUE,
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
    con.commit(); con.close()

def load_config():
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    return {"registry_path":"", "clients":[]}

def get_client(token: str):
    cfg = load_config()
    for c in cfg.get("clients", []):
        if c.get("token") == token:
            return c
    return None

def current_user():
    uid = session.get("user_id")
    if not uid:
        return None
    con = db()
    u = con.execute("SELECT id,email,role,is_active FROM users WHERE id=?", (uid,)).fetchone()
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
    try: audit("logout")
    except Exception: pass
    session.clear()
    return redirect(url_for("login"))

@app.route("/admin/audit")
@login_required
def admin_audit():
    init_db()
    con = db()
    events = con.execute("SELECT * FROM audit_log ORDER BY id DESC LIMIT 500").fetchall()
    con.close()
    return render_template("admin_audit.html", events=events)

@app.route("/admin/config")
@login_required
def admin_config():
    cfg = load_config()
    cfg_raw = json.dumps(cfg, indent=2, ensure_ascii=False)
    # convert dict clients to objects-like for template convenience
    class Obj(dict):
        __getattr__ = dict.get
    cfg_obj = Obj(cfg)
    cfg_obj["clients"] = [Obj(c) for c in (cfg.get("clients") or [])]
    return render_template("admin_config.html", cfg=cfg_obj, cfg_raw=cfg_raw)

def invoice_for_subscription(client_id: str) -> str:
    stamp = now_utc_dt().strftime("%Y%m%d")
    tail = (client_id or "0000")[-4:]
    return f"INV-{stamp}-{tail}"

def calc_next_due(period: str, base: datetime) -> str:
    if period == "year":
        return base.replace(year=base.year+1, day=min(base.day,28)).isoformat() + "Z"
    return add_months(base, 1).isoformat() + "Z"

@app.route("/s/<token>", methods=["GET","POST"])
def client_subscription(token: str):
    init_db()
    client = get_client(token)
    if not client:
        # clear, helpful 404
        return "Not Found: token not in config.json. Open /admin/config to verify tokens.", 404
    con = db()
    sub = con.execute("SELECT * FROM subscriptions WHERE client_id=?", (client["client_id"],)).fetchone()
    con.close()

    if request.method == "POST":
        if not sub:
            return render_template("client_subscription.html", client=client, sub=None, error="No subscription exists yet.")
        amount_kes = (request.form.get("amount_kes") or "").strip()
        method = (request.form.get("method") or "mpesa").strip().lower()
        reference = (request.form.get("reference") or "").strip()
        notes = (request.form.get("notes") or "").strip()
        if not amount_kes.isdigit() or int(amount_kes) <= 0:
            return render_template("client_subscription.html", client=client, sub=sub, error="Enter valid KES amount.")
        if len(reference) < 4:
            return render_template("client_subscription.html", client=client, sub=sub, error="Enter payment reference.")

        inv = invoice_for_subscription(client["client_id"])
        con = db()
        con.execute("""
          INSERT INTO payments (token, client_id, invoice_id, amount_kes, payment_type, method, reference, status, submitted_at_utc, notes)
          VALUES (?, ?, ?, ?, 'subscription', ?, ?, 'pending', ?, ?)
        """, (token, client["client_id"], inv, int(amount_kes), method, reference, now_utc(), notes))
        pid = con.execute("SELECT last_insert_rowid()").fetchone()[0]
        con.commit(); con.close()

        # client audit row (actor=null)
        con2 = db()
        con2.execute("""
          INSERT INTO audit_log (created_at_utc, actor_user_id, actor_email, action, entity_type, entity_id, details)
          VALUES (?, NULL, NULL, 'client_subscription_payment_submit', 'payment', ?, ?)
        """, (now_utc(), int(pid), f"client_id={client['client_id']}, invoice={inv}, kes={amount_kes}"))
        con2.commit(); con2.close()

        con3 = db()
        sub2 = con3.execute("SELECT * FROM subscriptions WHERE client_id=?", (client["client_id"],)).fetchone()
        con3.close()
        return render_template("client_subscription.html", client=client, sub=sub2, success=True)

    return render_template("client_subscription.html", client=client, sub=sub)

@app.route("/api/health")
def health():
    return jsonify({"ok": True, "time": now_utc()})

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", "5700"))
    app.run(host="0.0.0.0", port=port, debug=False)
