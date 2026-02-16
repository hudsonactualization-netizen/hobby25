#!/usr/bin/env python3
"""
GrowBiz Factory CLI v3 (Minimal)
- Reads a client input JSON (exported from Registry or built from onboarding)
- Copies a template into /sites/<client_id>-<slug>/
- Generates content.json from inputs
No external dependencies. Phone-friendly (Termux).
"""
from __future__ import annotations
import argparse, json, os, re, shutil
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent
TEMPLATES_DIR = ROOT / "templates"
SITES_DIR = ROOT / "sites"

def slugify(s: str) -> str:
    s = (s or "").strip().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = re.sub(r"-{2,}", "-", s).strip("-")
    return s or "site"

def normalize_whatsapp(v: str) -> str:
    """Accept +2547..., 2547..., 07... -> +2547..."""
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

def read_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)

def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def deep_update(base: dict, patch: dict) -> dict:
    for k, v in (patch or {}).items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            base[k] = deep_update(base[k], v)
        else:
            base[k] = v
    return base

def make_site(input_json: Path, template_name: str, out_dir: Path | None) -> Path:
    data = read_json(input_json)

    client_id = (data.get("client_id") or "").strip() or "CL-XXXX"
    business_name = (data.get("business_name") or "").strip() or "Your Business"
    slug = slugify(business_name)

    tpl_path = TEMPLATES_DIR / template_name
    if not tpl_path.exists():
        raise SystemExit(f"Template not found: {tpl_path}")

    dest = out_dir if out_dir else (SITES_DIR / f"{client_id}-{slug}")
    if dest.exists():
        raise SystemExit(f"Destination already exists: {dest} (delete it or choose another out dir)")

    shutil.copytree(tpl_path, dest)

    # Load template content.json and patch with inputs
    content_path = dest / "content.json"
    content = read_json(content_path)

    # Basic mappings
    wa = normalize_whatsapp(data.get("whatsapp_e164") or data.get("whatsapp") or "")
    phone = normalize_whatsapp(data.get("phone") or wa)
    email = (data.get("email") or "").strip()

    patch = {
        "business_name": business_name,
        "tagline": data.get("tagline") or content.get("tagline"),
        "about": data.get("about") or content.get("about"),
        "hours": data.get("hours") or content.get("hours"),
        "address": data.get("address") or content.get("address"),
        "map_link": data.get("map_link") or "",
        "mode": (data.get("mode") or content.get("mode") or "client-owned"),
        "contact": {
            "whatsapp_e164": wa or content.get("contact", {}).get("whatsapp_e164", ""),
            "phone": phone or content.get("contact", {}).get("phone", ""),
            "email": email or content.get("contact", {}).get("email", ""),
        },
        "primary_cta": {
            "label": data.get("primary_cta_label") or content.get("primary_cta", {}).get("label", "Chat on WhatsApp"),
            "type": "whatsapp",
            "value": wa or content.get("primary_cta", {}).get("value", ""),
            "prefill": data.get("primary_cta_prefill") or content.get("primary_cta", {}).get("prefill", "Hi!"),
        },
        "social": {
            "facebook": (data.get("facebook") or ""),
            "instagram": (data.get("instagram") or ""),
            "tiktok": (data.get("tiktok") or ""),
        },
        "seo": {
            "title": data.get("seo_title") or f"{business_name} | {data.get('city','').strip() or 'City'}",
            "description": data.get("seo_description") or content.get("seo", {}).get("description", ""),
            "keywords": data.get("seo_keywords") or content.get("seo", {}).get("keywords", ""),
        }
    }

    # Services: accept list of strings or list of {name,description}
    services = data.get("services")
    if services:
        if isinstance(services, list) and services and isinstance(services[0], str):
            patch["services"] = [{"name": s.strip(), "description": ""} for s in services if str(s).strip()]
        elif isinstance(services, list):
            patch["services"] = services

    # Branding (optional)
    brand_patch = {}
    for key in ("accent_color","background","text"):
        if data.get(key):
            brand_patch[key] = data[key]
    if brand_patch:
        patch["brand"] = deep_update(content.get("brand", {}), brand_patch)

    content = deep_update(content, patch)
    write_json(content_path, content)

    # Add a build metadata file
    meta = {
        "client_id": client_id,
        "business_name": business_name,
        "template": template_name,
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "output_path": str(dest)
    }
    write_json(dest / "growbiz.build.json", meta)

    return dest

def main():
    ap = argparse.ArgumentParser(description="GrowBiz Factory CLI v3 (Minimal)")
    ap.add_argument("--input", required=True, help="Path to input JSON (client export).")
    ap.add_argument("--template", default="biz-onepage", help="Template folder name under templates/.")
    ap.add_argument("--out", default="", help="Optional output folder. Defaults to sites/<client_id>-<slug>.")
    args = ap.parse_args()

    input_json = Path(args.input).expanduser().resolve()
    out_dir = Path(args.out).expanduser().resolve() if args.out else None

    dest = make_site(input_json=input_json, template_name=args.template, out_dir=out_dir)
    print("✅ Site generated:", dest)
    print("Open index.html in a browser, or deploy the folder to Vercel/Netlify.")

if __name__ == "__main__":
    main()
