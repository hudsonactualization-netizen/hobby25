#!/usr/bin/env python3
"""
GrowBiz Admin Dashboard v3 (Lite)
Phone-friendly local dashboard to view Registry (XLSX) and export client JSON for Factory.

Features:
- Reads Part 01 Registry XLSX (Clients, Sites, Payments, ChangeRequests)
- Shows summary stats and tables
- Exports a selected client to Factory input JSON (Part 04 compatible)

Run:
  pip install -r requirements.txt
  python app.py
Open:
  http://127.0.0.1:5000

Config:
  config.json -> registry_path
"""
from __future__ import annotations
import json
from pathlib import Path
from flask import Flask, jsonify, render_template, request, send_file
import openpyxl
import re
from datetime import datetime

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "config.json"

app = Flask(__name__)

def load_config() -> dict:
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    return {"registry_path": ""}

def get_registry_path() -> Path:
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

def read_registry() -> dict:
    path = get_registry_path()
    if not path.exists():
        return {"path": str(path), "ok": False, "error": "Registry file not found. Set config.json registry_path or upload a file."}
    wb = openpyxl.load_workbook(path, data_only=True)
    data = {
        "path": str(path),
        "ok": True,
        "Clients": sheet_to_rows(wb, "Clients"),
        "Sites": sheet_to_rows(wb, "Sites"),
        "Payments": sheet_to_rows(wb, "Payments"),
        "ChangeRequests": sheet_to_rows(wb, "ChangeRequests"),
    }
    return data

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

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/health")
def health():
    cfg = load_config()
    return jsonify({"ok": True, "registry_path": cfg.get("registry_path",""), "server_time": datetime.utcnow().isoformat() + "Z"})

@app.route("/api/summary")
def summary():
    reg = read_registry()
    if not reg.get("ok"):
        return jsonify(reg), 400
    clients = reg["Clients"]
    sites = reg["Sites"]
    payments = reg["Payments"]
    changes = reg["ChangeRequests"]
    active = sum(1 for c in clients if str(c.get("status","")).lower().strip() == "active")
    leads = sum(1 for c in clients if str(c.get("status","")).lower().strip() in ("lead","prospect","new"))
    deployed = sum(1 for s in sites if str(s.get("build_status","")).lower().strip() in ("deployed","live"))
    pending_pay = sum(1 for p in payments if str(p.get("status","")).lower().strip() == "pending")
    return jsonify({
        "ok": True,
        "registry_path": reg["path"],
        "counts": {
            "clients_total": len(clients),
            "clients_active": active,
            "clients_leads": leads,
            "sites_total": len(sites),
            "sites_deployed": deployed,
            "payments_total": len(payments),
            "payments_pending": pending_pay,
            "change_requests_total": len(changes),
        }
    })

@app.route("/api/table/<name>")
def table(name: str):
    reg = read_registry()
    if not reg.get("ok"):
        return jsonify(reg), 400
    key = name.strip()
    if key not in ("Clients","Sites","Payments","ChangeRequests"):
        return jsonify({"ok": False, "error": "Unknown table"}), 404
    return jsonify({"ok": True, "rows": reg[key]})

@app.route("/api/upload_registry", methods=["POST"])
def upload_registry():
    # Upload XLSX and save to /data then update config.json registry_path
    if "file" not in request.files:
        return jsonify({"ok": False, "error": "No file uploaded"}), 400
    f = request.files["file"]
    if not f.filename.lower().endswith(".xlsx"):
        return jsonify({"ok": False, "error": "Please upload an .xlsx file"}), 400
    dest = ROOT / "data" / "GrowBiz_v3_Registry.xlsx"
    f.save(dest)
    cfg = load_config()
    cfg["registry_path"] = str(dest)
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    return jsonify({"ok": True, "saved_to": str(dest)})

@app.route("/api/export_client")
def export_client():
    client_id = (request.args.get("client_id") or "").strip()
    if not client_id:
        return jsonify({"ok": False, "error": "client_id is required"}), 400
    reg = read_registry()
    if not reg.get("ok"):
        return jsonify(reg), 400

    clients = reg["Clients"]
    sites = reg["Sites"]

    client = next((c for c in clients if str(c.get("client_id","")).strip() == client_id), None)
    if not client:
        return jsonify({"ok": False, "error": f"Client not found: {client_id}"}), 404

    site = next((s for s in sites if str(s.get("client_id","")).strip() == client_id), None)

    export = {
        "client_id": str(client.get("client_id","")).strip(),
        "business_name": (client.get("business_name") or "").strip(),
        "city": (client.get("city") or "").strip(),
        "whatsapp_e164": normalize_whatsapp((client.get("whatsapp_e164") or "").strip()),
        "email": (client.get("email") or "").strip(),
        "package_tier": (client.get("package_tier") or "").strip(),
        "mode": (client.get("mode") or "client-owned").strip(),
        # Fill these from onboarding later (or from notes if you extend the registry):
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

    out_dir = ROOT / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{client_id}_client_export.json"
    out_path.write_text(json.dumps(export, indent=2, ensure_ascii=False), encoding="utf-8")
    return send_file(out_path, as_attachment=True, download_name=out_path.name)

@app.route("/api/set_registry_path", methods=["POST"])
def set_registry_path():
    body = request.get_json(silent=True) or {}
    p = (body.get("registry_path") or "").strip()
    if not p:
        return jsonify({"ok": False, "error": "registry_path is required"}), 400
    cfg = load_config()
    cfg["registry_path"] = p
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    return jsonify({"ok": True, "registry_path": p})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
