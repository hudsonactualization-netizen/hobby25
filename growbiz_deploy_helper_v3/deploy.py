#!/usr/bin/env python3
"""
GrowBiz Deploy Helper v3 (Minimal, Working)
- Deploys an existing generated static site folder using Vercel CLI (recommended)
- Captures the deployment URL
- Writes results to outputs/deploy_result.json and outputs/deploy_result.csv

Requirements for Vercel:
- Node.js installed
- Vercel CLI installed: npm i -g vercel
- Logged in: vercel login

Netlify: This helper can generate a deploy command file; you can run netlify CLI if installed.
"""
from __future__ import annotations
import argparse, json, os, re, subprocess, sys
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent
OUTPUTS = ROOT / "outputs"

URL_RE = re.compile(r"https?://[^\s]+")

def run(cmd: list[str], cwd: Path | None = None) -> str:
    p = subprocess.run(cmd, cwd=str(cwd) if cwd else None, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    out = p.stdout or ""
    if p.returncode != 0:
        raise SystemExit(f"Command failed ({p.returncode}): {' '.join(cmd)}\n\n{out}")
    return out

def extract_url(text: str) -> str:
    urls = URL_RE.findall(text)
    # Prefer .vercel.app links if present
    for u in urls[::-1]:
        if "vercel.app" in u:
            return u.rstrip(").,")
    return (urls[-1].rstrip(").,") if urls else "")

def write_outputs(result: dict) -> None:
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    (OUTPUTS / "deploy_result.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    # CSV (paste-friendly)
    headers = ["timestamp_utc","provider","site_path","deploy_url","notes"]
    row = [result.get("timestamp_utc",""), result.get("provider",""), result.get("site_path",""),
           result.get("deploy_url",""), result.get("notes","")]
    csv = ",".join(headers) + "\n" + ",".join('"' + str(x).replace('"','""') + '"' for x in row) + "\n"
    (OUTPUTS / "deploy_result.csv").write_text(csv, encoding="utf-8")

def vercel_deploy(site_dir: Path, prod: bool) -> dict:
    cmd = ["vercel", "--yes"]
    if prod:
        cmd.append("--prod")
    out = run(cmd, cwd=site_dir)
    url = extract_url(out)
    return {"provider":"vercel", "raw_output": out[-4000:], "deploy_url": url}

def netlify_prepare(site_dir: Path) -> dict:
    # We don't execute by default because many users won't have netlify CLI installed.
    # Instead, we output the exact command to run.
    cmd = f'netlify deploy --dir "{site_dir}" --prod'
    return {"provider":"netlify", "deploy_command": cmd, "deploy_url": ""}

def main():
    ap = argparse.ArgumentParser(description="GrowBiz Deploy Helper v3 (Minimal)")
    ap.add_argument("--site", required=True, help="Path to generated site folder (contains index.html).")
    ap.add_argument("--provider", default="vercel", choices=["vercel","netlify"], help="Deploy provider.")
    ap.add_argument("--prod", action="store_true", help="Deploy to production (Vercel: --prod).")
    ap.add_argument("--client_id", default="", help="Optional client_id for registry write-back convenience.")
    ap.add_argument("--site_id", default="", help="Optional site_id for registry write-back convenience.")
    args = ap.parse_args()

    site_dir = Path(args.site).expanduser().resolve()
    if not site_dir.exists():
        raise SystemExit(f"Site folder not found: {site_dir}")
    if not (site_dir / "index.html").exists():
        raise SystemExit("index.html not found. Provide the generated site folder (not the parent folder).")

    timestamp = datetime.utcnow().isoformat() + "Z"

    if args.provider == "vercel":
        result = vercel_deploy(site_dir, prod=args.prod)
        notes = "Run: vercel login (first time). If asked for scope, choose your account."
    else:
        result = netlify_prepare(site_dir)
        notes = "Install Netlify CLI: npm i -g netlify-cli then run the printed deploy_command."

    # Build registry paste-back suggestion
    pasteback = {}
    if args.client_id or args.site_id:
        pasteback = {
            "client_id": args.client_id,
            "site_id": args.site_id,
            "deploy_provider": result.get("provider",""),
            "deploy_url": result.get("deploy_url",""),
            "domain_status": "pending",
            "ssl_status": "pending",
            "last_deployed_at": timestamp,
            "build_status": "deployed" if result.get("deploy_url") else "prepared"
        }

    final = {
        "timestamp_utc": timestamp,
        "provider": result.get("provider",""),
        "site_path": str(site_dir),
        "deploy_url": result.get("deploy_url",""),
        "notes": notes,
        "registry_pasteback": pasteback,
        "provider_details": {k:v for k,v in result.items() if k not in ("provider","deploy_url")}
    }

    write_outputs(final)

    print("✅ Deploy helper completed.")
    print("Provider:", final["provider"])
    if final["deploy_url"]:
        print("Live URL:", final["deploy_url"])
    else:
        print("No live URL captured (provider prepared). Check outputs/deploy_result.json.")
        if final["provider"] == "netlify":
            print("Run this command:", final["provider_details"].get("deploy_command",""))
    print("Saved: outputs/deploy_result.json and outputs/deploy_result.csv")

if __name__ == "__main__":
    main()
