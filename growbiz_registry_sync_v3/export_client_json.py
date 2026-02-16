#!/usr/bin/env python3
"""
GrowBiz v3 – Registry Sync Helper (Export)
- Reads GrowBiz_v3 registry XLSX (Part 01 format)
- Exports one client into JSON format required by Factory CLI (Part 04)

Usage:
  python export_client_json.py --registry GrowBiz_v3_Client_Registry_Template.xlsx --client_id CL-0001
Outputs:
  outputs/<client_id>_client_export.json
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

try:
    import openpyxl
except ImportError:
    raise SystemExit("Missing dependency: openpyxl. Install with: pip install openpyxl")

def sheet_to_rows(wb, name: str) -> list[dict]:
    ws = wb[name]
    headers = [c.value for c in ws[1]]
    out = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if all(v is None or str(v).strip()=="" for v in r):
            continue
        out.append({headers[i]: r[i] for i in range(len(headers))})
    return out

def main():
    ap = argparse.ArgumentParser(description="Export one client from registry to factory input JSON")
    ap.add_argument("--registry", required=True, help="Path to registry XLSX (Part 01).")
    ap.add_argument("--client_id", required=True, help="Client ID (e.g., CL-0001).")
    ap.add_argument("--site_id", default="", help="Optional Site ID. If provided, include site fields where relevant.")
    args = ap.parse_args()

    reg_path = Path(args.registry).expanduser().resolve()
    if not reg_path.exists():
        raise SystemExit(f"Registry not found: {reg_path}")

    wb = openpyxl.load_workbook(reg_path, data_only=True)
    if "Clients" not in wb.sheetnames or "Sites" not in wb.sheetnames:
        raise SystemExit("Registry must include sheets: Clients and Sites")

    clients = sheet_to_rows(wb, "Clients")
    sites = sheet_to_rows(wb, "Sites")

    client = next((c for c in clients if str(c.get("client_id","")).strip() == args.client_id), None)
    if not client:
        raise SystemExit(f"Client not found: {args.client_id}")

    site = None
    if args.site_id:
        site = next((s for s in sites if str(s.get("site_id","")).strip() == args.site_id), None)
        if not site:
            raise SystemExit(f"Site not found: {args.site_id}")
    else:
        site = next((s for s in sites if str(s.get("client_id","")).strip() == args.client_id), None)

    # Build factory input JSON (Part 04-compatible)
    export = {
        "client_id": str(client.get("client_id","")).strip(),
        "business_name": (client.get("business_name") or "").strip(),
        "city": (client.get("city") or "").strip(),
        "whatsapp_e164": (client.get("whatsapp_e164") or "").strip(),
        "email": (client.get("email") or "").strip(),
        "package_tier": (client.get("package_tier") or "").strip(),
        "mode": (client.get("mode") or "client-owned").strip(),
        # Optional content fields may be stored in notes; you can extend this later.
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

    out_dir = Path(__file__).resolve().parent / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{args.client_id}_client_export.json"
    out_path.write_text(json.dumps(export, indent=2, ensure_ascii=False), encoding="utf-8")

    print("✅ Exported:", out_path)

if __name__ == "__main__":
    main()
