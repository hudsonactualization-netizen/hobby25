#!/usr/bin/env python3
"""
GrowBiz v3 – Registry Sync Helper (Import Deploy Result)
- Reads deploy_result.json (from Part 05)
- Prints a paste-ready CSV line for updating the Sites sheet
- Also writes outputs/registry_sites_update.csv

Usage:
  python import_deploy_result.py --deploy_result outputs/deploy_result.json
"""
from __future__ import annotations
import argparse, json
from pathlib import Path

def main():
    ap = argparse.ArgumentParser(description="Import deploy result and generate registry update CSV")
    ap.add_argument("--deploy_result", required=True, help="Path to deploy_result.json from Part 05.")
    args = ap.parse_args()

    p = Path(args.deploy_result).expanduser().resolve()
    if not p.exists():
        raise SystemExit(f"deploy_result.json not found: {p}")

    data = json.loads(p.read_text(encoding="utf-8"))
    pb = data.get("registry_pasteback") or {}

    # Minimal columns expected in Sites sheet (Part 01)
    cols = ["site_id","client_id","deploy_provider","deploy_url","custom_domain","domain_status","ssl_status","last_deployed_at","build_status"]
    row = [
        pb.get("site_id",""),
        pb.get("client_id",""),
        pb.get("deploy_provider",""),
        pb.get("deploy_url",""),
        pb.get("custom_domain",""),
        pb.get("domain_status","pending"),
        pb.get("ssl_status","pending"),
        pb.get("last_deployed_at", data.get("timestamp_utc","")),
        pb.get("build_status","prepared"),
    ]

    # Write to outputs
    out_dir = Path(__file__).resolve().parent / "outputs"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "registry_sites_update.csv"
    csv = ",".join(cols) + "\n" + ",".join('"' + str(x).replace('"','""') + '"' for x in row) + "\n"
    out_path.write_text(csv, encoding="utf-8")

    print("✅ Generated registry update:", out_path)
    print("\nPaste-ready row (CSV):")
    print(csv)

if __name__ == "__main__":
    main()
