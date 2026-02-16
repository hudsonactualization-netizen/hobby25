#!/usr/bin/env python3
"""
Sync confirmed payments into Part 01 Registry XLSX (Payments sheet).

Reads local SQLite payments.db and appends any PAID payments not yet synced.
Stores state in sync_state.json

Usage:
  pip install openpyxl
  python sync_payments_to_registry.py --registry "/path/to/GrowBiz_v3_Client_Registry_Template.xlsx"
"""
from __future__ import annotations
import argparse, json, sqlite3, re
from pathlib import Path
from datetime import datetime

try:
    import openpyxl
except ImportError:
    raise SystemExit("Missing dependency: openpyxl. Install with: pip install openpyxl")

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "payments.db"
STATE_PATH = ROOT / "sync_state.json"

def now_utc():
    return datetime.utcnow().isoformat() + "Z"

def load_state():
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return {"last_synced_payment_id": 0}

def save_state(s):
    STATE_PATH.write_text(json.dumps(s, indent=2), encoding="utf-8")

def fetch_paid_new(last_id: int):
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    rows = con.execute("""
      SELECT * FROM payments WHERE id > ? AND status='paid' ORDER BY id ASC
    """, (last_id,)).fetchall()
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
    last_id = int(state.get("last_synced_payment_id", 0))
    rows = fetch_paid_new(last_id)
    if not rows:
        print("No new PAID payments to sync.")
        return

    wb = openpyxl.load_workbook(reg)
    if "Payments" not in wb.sheetnames:
        raise SystemExit("Registry missing sheet: Payments")
    ws = wb["Payments"]

    headers = [c.value for c in ws[1]]
    idx = {h:i for i,h in enumerate(headers)}

    # Columns expected in Part 01 Payments:
    # payment_id, client_id, invoice_id, amount_kes, type, status, method, reference, paid_at, notes
    def next_payment_id(n: int) -> str:
        return f"PM-{n:04d}"

    existing = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        pid = r[idx.get("payment_id",0)] if "payment_id" in idx else None
        if pid:
            existing.append(str(pid))
    max_n = 0
    for pid in existing:
        m = re.match(r"PM-(\d+)", pid.strip())
        if m:
            max_n = max(max_n, int(m.group(1)))

    n = max_n
    for r in rows:
        n += 1
        ws.append([
            next_payment_id(n),
            r["client_id"],
            r["invoice_id"],
            int(r["amount_kes"]),
            r["payment_type"],
            r["status"],
            r["method"],
            r["reference"] or "",
            (r["confirmed_at_utc"] or r["submitted_at_utc"])[:10],
            r["notes"] or ""
        ])
        last_id = r["id"]

    wb.save(reg)
    state["last_synced_payment_id"] = last_id
    state["last_synced_at_utc"] = now_utc()
    save_state(state)
    print(f"✅ Synced {len(rows)} payments into Registry. Last synced payment id: {last_id}")

if __name__ == "__main__":
    main()
