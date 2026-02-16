#!/usr/bin/env python3
"""
GrowBiz Payments + Subscriptions v3 (Lite)
- Local admin + optional client payment submission form (shareable token link)
- Stores payments + subscriptions in SQLite
- Validates invoice references (basic format) and prevents obvious duplicates
- Exports CSVs
- Optional sync to Part 01 Registry XLSX (Payments sheet + Clients status helpers)

Run:
  pip install -r requirements.txt
  python app.py

Admin:
  http://127.0.0.1:5600/admin

Client payment submit:
  http://127.0.0.1:5600/p/<TOKEN>
"""
from __future__ import annotations
import json, sqlite3, re
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, send_file, abort

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "payments.db"
CONFIG_PATH = ROOT / "config.json"
EXPORTS_DIR = ROOT / "exports"
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

INV_RE = re.compile(r"^INV-\d{4,}$", re.IGNORECASE)

app = Flask(__name__)

def now_utc():
    return datetime.utcnow().isoformat() + "Z"

def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = db()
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
    return {"clients": []}

def get_client(token: str):
    cfg = load_config()
    for c in cfg.get("clients", []):
        if c.get("token") == token:
            return c
    return None

def validate_invoice(inv: str) -> bool:
    return bool(INV_RE.match((inv or "").strip()))

@app.route("/")
def home():
    return render_template("home.html", cfg=load_config())

@app.route("/p/<token>", methods=["GET","POST"])
def pay(token: str):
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
            return render_template("pay.html", client=client, error="Invoice number must look like INV-0001.")
        if not amount_kes.isdigit() or int(amount_kes) <= 0:
            return render_template("pay.html", client=client, error="Enter a valid amount in KES.")
        if payment_type not in ("deposit","balance","maintenance","other"):
            payment_type = "other"

        con = db()
        # prevent obvious duplicates: same invoice + amount + ref
        dup = con.execute("""
          SELECT id FROM payments
          WHERE client_id=? AND invoice_id=? AND amount_kes=? AND COALESCE(reference,'')=COALESCE(?, '')
          LIMIT 1
        """, (client["client_id"], invoice_id, int(amount_kes), reference)).fetchone()
        if dup:
            con.close()
            return render_template("pay.html", client=client, success=True, message="We already received this entry. ✅")

        con.execute("""
          INSERT INTO payments (token, client_id, invoice_id, amount_kes, payment_type, method, reference, status, submitted_at_utc, notes)
          VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', ?, ?)
        """, (token, client["client_id"], invoice_id, int(amount_kes), payment_type, method, reference, now_utc(), notes))
        con.commit()
        con.close()
        return render_template("pay.html", client=client, success=True, message="Submitted ✅ We will confirm shortly.")

    return render_template("pay.html", client=client)

@app.route("/admin")
def admin():
    init_db()
    con = db()
    pays = con.execute("SELECT * FROM payments ORDER BY id DESC LIMIT 200").fetchall()
    subs = con.execute("SELECT * FROM subscriptions ORDER BY id DESC LIMIT 200").fetchall()
    con.close()
    return render_template("admin.html", pays=pays, subs=subs, cfg=load_config())

@app.route("/admin/confirm_payment", methods=["POST"])
def confirm_payment():
    init_db()
    rid = (request.form.get("id") or "").strip()
    if not rid.isdigit():
        return redirect(url_for("admin"))
    con = db()
    con.execute("UPDATE payments SET status='paid', confirmed_at_utc=? WHERE id=?", (now_utc(), int(rid)))
    con.commit()
    con.close()
    return redirect(url_for("admin"))

@app.route("/admin/reject_payment", methods=["POST"])
def reject_payment():
    init_db()
    rid = (request.form.get("id") or "").strip()
    if not rid.isdigit():
        return redirect(url_for("admin"))
    con = db()
    con.execute("UPDATE payments SET status='rejected', confirmed_at_utc=? WHERE id=?", (now_utc(), int(rid)))
    con.commit()
    con.close()
    return redirect(url_for("admin"))

@app.route("/admin/add_subscription", methods=["POST"])
def add_subscription():
    init_db()
    client_id = (request.form.get("client_id") or "").strip()
    plan = (request.form.get("plan") or "Starter Care").strip()
    period = (request.form.get("period") or "monthly").strip()
    amount = (request.form.get("amount_kes") or "").strip()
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
    con.commit()
    con.close()
    return redirect(url_for("admin"))

@app.route("/admin/export_payments_csv")
def export_payments_csv():
    init_db()
    con = db()
    rows = con.execute("SELECT * FROM payments ORDER BY id DESC").fetchall()
    con.close()
    import csv
    path = EXPORTS_DIR / "payments_export.csv"
    cols = ["id","client_id","invoice_id","amount_kes","payment_type","method","reference","status","submitted_at_utc","confirmed_at_utc","notes"]
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([r[c] for c in cols])
    return send_file(path, as_attachment=True, download_name=path.name)

@app.route("/admin/export_subscriptions_csv")
def export_subscriptions_csv():
    init_db()
    con = db()
    rows = con.execute("SELECT * FROM subscriptions ORDER BY id DESC").fetchall()
    con.close()
    import csv
    path = EXPORTS_DIR / "subscriptions_export.csv"
    cols = ["id","client_id","plan","status","period","amount_kes","started_at_utc","next_due_utc","last_paid_utc","notes"]
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([r[c] for c in cols])
    return send_file(path, as_attachment=True, download_name=path.name)

@app.route("/api/health")
def health():
    return {"ok": True, "server_time": now_utc(), "db_path": str(DB_PATH)}

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5600, debug=False)
