#!/usr/bin/env python3
"""
GrowBiz Client Portal v3 (Lite)
- No login. Each client uses a secret link token.
- Clients submit change requests + optional links.
- Requests are stored locally in SQLite (data/portal.db).
- Admin can view requests and export CSV.
- Optional sync script can append requests to Registry XLSX ChangeRequests sheet.

Run:
  pip install -r requirements.txt
  python app.py

Open (admin):
  http://127.0.0.1:5500/admin

Client link:
  http://127.0.0.1:5500/c/<TOKEN>

Config:
  config.json holds client tokens and display names.
"""
from __future__ import annotations
import json, sqlite3
from pathlib import Path
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, jsonify, send_file, abort

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "portal.db"
CONFIG_PATH = ROOT / "config.json"
EXPORTS_DIR = ROOT / "exports"
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)

def now_utc() -> str:
    return datetime.utcnow().isoformat() + "Z"

def load_config() -> dict:
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    return {"clients": []}

def save_config(cfg: dict) -> None:
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")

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
    con.commit()
    con.close()

def get_client_by_token(token: str) -> dict | None:
    cfg = load_config()
    for c in cfg.get("clients", []):
        if c.get("token") == token:
            return c
    return None

@app.route("/")
def home():
    return render_template("home.html", cfg=load_config())

@app.route("/c/<token>", methods=["GET","POST"])
def client_portal(token: str):
    client = get_client_by_token(token)
    if not client:
        abort(404)

    if request.method == "POST":
        summary = (request.form.get("request_summary") or "").strip()
        details = (request.form.get("details") or "").strip()
        asset_links = (request.form.get("asset_links") or "").strip()
        urgency = (request.form.get("urgency") or "normal").strip()
        channel = (request.form.get("channel") or "portal").strip()

        if len(summary) < 5:
            return render_template("client.html", client=client, error="Please describe the request (at least 5 characters).")

        con = db()
        con.execute("""
          INSERT INTO change_requests (token, client_id, business_name, submitted_at_utc, channel, request_summary, details, asset_links, urgency)
          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            token,
            client.get("client_id",""),
            client.get("business_name",""),
            now_utc(),
            channel,
            summary,
            details,
            asset_links,
            urgency
        ))
        con.commit()
        con.close()

        return render_template("client.html", client=client, success=True)

    return render_template("client.html", client=client)

@app.route("/admin")
def admin():
    init_db()
    con = db()
    rows = con.execute("SELECT * FROM change_requests ORDER BY id DESC LIMIT 200").fetchall()
    con.close()
    return render_template("admin.html", rows=rows, cfg=load_config())

@app.route("/admin/export_csv")
def export_csv():
    init_db()
    con = db()
    rows = con.execute("SELECT * FROM change_requests ORDER BY id DESC").fetchall()
    con.close()

    path = EXPORTS_DIR / "change_requests_export.csv"
    cols = ["id","client_id","business_name","submitted_at_utc","channel","urgency","status","request_summary","details","asset_links"]
    import csv
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([r[c] for c in cols])

    return send_file(path, as_attachment=True, download_name=path.name)

@app.route("/admin/set_status", methods=["POST"])
def set_status():
    init_db()
    rid = (request.form.get("id") or "").strip()
    status = (request.form.get("status") or "").strip()
    if not rid.isdigit():
        return redirect(url_for("admin"))
    if status not in ("new","in_scope","quoted","approved","in_progress","done","rejected"):
        status = "new"
    con = db()
    con.execute("UPDATE change_requests SET status=? WHERE id=?", (status, int(rid)))
    con.commit()
    con.close()
    return redirect(url_for("admin"))

@app.route("/api/clients")
def api_clients():
    return jsonify(load_config().get("clients", []))

@app.route("/api/health")
def api_health():
    return jsonify({"ok": True, "server_time": now_utc(), "db_path": str(DB_PATH)})

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5500, debug=False)
