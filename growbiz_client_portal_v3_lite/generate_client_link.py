#!/usr/bin/env python3
"""
Generate a secret client portal link token and store it in config.json

Usage:
  python generate_client_link.py --client_id CL-0001 --business_name "Amigos Kinyozi" --contact_whatsapp +2547...
"""
from __future__ import annotations
import argparse, json, secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG_PATH = ROOT / "config.json"

def load():
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    return {"clients":[]}

def save(cfg):
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--client_id", required=True)
    ap.add_argument("--business_name", required=True)
    ap.add_argument("--contact_whatsapp", default="")
    args = ap.parse_args()

    cfg = load()
    token = secrets.token_urlsafe(16)

    # replace existing if found
    clients = cfg.get("clients", [])
    for c in clients:
        if c.get("client_id") == args.client_id:
            c.update({
                "business_name": args.business_name,
                "contact_whatsapp": args.contact_whatsapp,
                "token": token
            })
            save(cfg)
            print("✅ Updated client token.")
            print("Client link token:", token)
            return

    clients.append({
        "client_id": args.client_id,
        "business_name": args.business_name,
        "contact_whatsapp": args.contact_whatsapp,
        "token": token
    })
    cfg["clients"] = clients
    save(cfg)
    print("✅ Added client token.")
    print("Client link token:", token)

if __name__ == "__main__":
    main()
