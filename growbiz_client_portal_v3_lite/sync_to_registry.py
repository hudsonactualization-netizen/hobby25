#!/usr/bin/env python3
"""
Sync Client Portal requests into the Part 01 Registry XLSX (ChangeRequests sheet).

Reads SQLite DB and appends any rows not yet synced (tracked by last synced id).
Stores state in sync_state.json

Usage:
  pip install openpyxl
  python sync_to_registry.py --registry "/path/to/GrowBiz_v3_Client_Registry_Template.xlsx"
"""
from __future__ import annotations
import argparse, json, sqlite3
from pathlib import Path
from datetime import datetime

try:
    import openpyxl
except ImportError:
    raise SystemExit("Missing dependency: openpyxl. Install with: pip install openpyxl")

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "portal.db"
STATE_PATH = ROOT / "sync_state.json"

def now_utc():
    return datetime.utcnow().isoformat() + "Z"

def load_state():
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return {"last_synced_id": 0}

def save_state(s):
    STATE_PATH.write_text(json.dumps(s, indent=2), encoding="utf-8")

def fetch_new(last_id: int):
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    rows = con.execute("SELECT * FROM change_requests WHERE id > ? ORDER BY id ASC", (last_id,)).fetchall()
    con.close()
    return rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--registry", required=True, help="Path to Part 01 Registry XLSX")
    args = ap.parse_args()

    reg = Path(args.registry).expanduser().resolve()
    if not reg.exists():
        raise SystemExit(f"Registry not found: {reg}")

    state = load_state()
    last_id = int(state.get("last_synced_id", 0))
    rows = fetch_new(last_id)
    if not rows:
        print("No new requests to sync.")
        return

    wb = openpyxl.load_workbook(reg)
    if "ChangeRequests" not in wb.sheetnames:
        raise SystemExit("Registry missing sheet: ChangeRequests")
    ws = wb["ChangeRequests"]

    # Detect headers and column indexes
    headers = [c.value for c in ws[1]]
    idx = {h:i for i,h in enumerate(headers)}

    # Columns expected in Part 01 ChangeRequests:
    # request_id, client_id, site_id, requested_at, channel, request_summary, scope_status, quote_kes, approval_status, completed_at, notes
    def next_request_id(n: int) -> str:
        return f"CR-{n:04d}"

    # Determine next CR number by scanning existing request_id
    existing = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        rid = r[idx.get("request_id",0)] if "request_id" in idx else None
        if rid:
            existing.append(str(rid))
    max_n = 0
    for rid in existing:
        m = __import__("re").match(r"CR-(\d+)", rid.strip())
        if m:
            max_n = max(max_n, int(m.group(1)))

    n = max_n
    for r in rows:
        n += 1
        ws.append([
            next_request_id(n),
            r["client_id"],
            "",  # site_id optional (can be filled later)
            r["submitted_at_utc"][:10],
            r["channel"],
            r["request_summary"],
            "pending",
            "",
            "pending",
            "",
            f"Urgency: {r['urgency']} | Details: {r['details'] or ''} | Assets: {r['asset_links'] or ''}"
        ])
        last_id = r["id"]

    wb.save(reg)
    state["last_synced_id"] = last_id
    state["last_synced_at_utc"] = now_utc()
    save_state(state)
    print(f"✅ Synced {len(rows)} requests into Registry. Last synced id: {last_id}")

if __name__ == "__main__":
    main()
