# Part 49: PART49-20260213-cbaf3f62
from __future__ import annotations
import os, sqlite3, json, zipfile, shutil
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional, Tuple

try:
    from . import db as dbs
    DB_PATH = dbs.DB_PATH
except Exception:
    DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "settings.db")

EXPORT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "exports")
DEFAULT_SITES_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "generated_sites")

def _utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00","Z")

def _con():
    return sqlite3.connect(DB_PATH)

def ensure_tables():
    os.makedirs(EXPORT_DIR, exist_ok=True)
    con = _con()
    try:
        con.execute("""
        CREATE TABLE IF NOT EXISTS export_jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at_utc TEXT NOT NULL,
            created_by TEXT NOT NULL,
            site_slug TEXT NOT NULL,
            target TEXT NOT NULL,
            label TEXT,
            status TEXT NOT NULL,
            status_detail TEXT,
            file_path TEXT,
            manifest_json TEXT
        )""")
        con.commit()
    finally:
        con.close()

def list_generated_sites(sites_dir: Optional[str]=None) -> List[str]:
    base = sites_dir or DEFAULT_SITES_DIR
    if not os.path.isdir(base):
        return []
    slugs = []
    for name in sorted(os.listdir(base)):
        p = os.path.join(base, name)
        if os.path.isdir(p) and os.path.isfile(os.path.join(p, "index.html")):
            slugs.append(name)
    return slugs

def _zip_dir(src_dir: str, zip_path: str):
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(src_dir):
            for fn in files:
                ap = os.path.join(root, fn)
                rel = os.path.relpath(ap, src_dir)
                z.write(ap, rel)

def create_export(created_by: str, site_slug: str, target: str="generic", label: str="") -> int:
    ensure_tables()
    job_id = None
    con = _con()
    try:
        now = _utc_now()
        con.execute(
            "INSERT INTO export_jobs (created_at_utc, created_by, site_slug, target, label, status, status_detail) VALUES (?,?,?,?,?,?,?)",
            (now, created_by or "system", site_slug, target, label or "", "queued", "Queued for export")
        )
        con.commit()
        job_id = int(con.execute("SELECT last_insert_rowid()").fetchone()[0])
    finally:
        con.close()
    # run immediately (sync) for v4 simplicity
    run_export(job_id)
    return int(job_id)

def get_job(job_id: int) -> Dict[str, Any]:
    ensure_tables()
    con = _con()
    try:
        row = con.execute("SELECT id, created_at_utc, created_by, site_slug, target, label, status, status_detail, file_path, manifest_json FROM export_jobs WHERE id=?",(job_id,)).fetchone()
        if not row:
            return {}
        keys = ["id","created_at_utc","created_by","site_slug","target","label","status","status_detail","file_path","manifest_json"]
        d = dict(zip(keys, row))
        try:
            d["manifest"] = json.loads(d.get("manifest_json") or "{}")
        except Exception:
            d["manifest"] = {}
        return d
    finally:
        con.close()

def list_jobs(limit: int=50) -> List[Dict[str, Any]]:
    ensure_tables()
    con = _con()
    try:
        rows = con.execute("SELECT id, created_at_utc, created_by, site_slug, target, label, status, status_detail, file_path FROM export_jobs ORDER BY id DESC LIMIT ?", (int(limit),)).fetchall()
        out = []
        for r in rows:
            out.append({
                "id": r[0], "created_at_utc": r[1], "created_by": r[2],
                "site_slug": r[3], "target": r[4], "label": r[5],
                "status": r[6], "status_detail": r[7], "file_path": r[8]
            })
        return out
    finally:
        con.close()

def _update(job_id: int, status: str, detail: str="", file_path: str="", manifest: Optional[Dict[str,Any]]=None):
    con = _con()
    try:
        con.execute(
            "UPDATE export_jobs SET status=?, status_detail=?, file_path=?, manifest_json=? WHERE id=?",
            (status, detail or "", file_path or "", json.dumps(manifest or {}), int(job_id))
        )
        con.commit()
    finally:
        con.close()

def run_export(job_id: int):
    ensure_tables()
    job = get_job(job_id)
    if not job:
        return
    slug = job["site_slug"]
    src = os.path.join(DEFAULT_SITES_DIR, slug)
    if not os.path.isdir(src):
        _update(job_id, "failed", f"Missing source folder: {src}")
        return
    if not os.path.isfile(os.path.join(src, "index.html")):
        _update(job_id, "failed", "Missing index.html in generated site")
        return

    safe_label = (job.get("label") or "").strip().replace(" ", "-")[:40]
    name = f"{slug}_{job_id}"
    if safe_label:
        name += "_" + safe_label
    zip_path = os.path.join(EXPORT_DIR, name + ".zip")

    try:
        # create a deploy manifest
        manifest = {
            "site_slug": slug,
            "created_at_utc": _utc_now(),
            "recommended": {
                "github_pages": {
                    "repo_name": slug,
                    "publish_dir": ".",
                    "notes": "Upload contents or push repo, then enable Pages on main branch."
                },
                "netlify": {
                    "build_command": "",
                    "publish_dir": ".",
                    "notes": "Drag-and-drop the ZIP contents into Netlify site deploy."
                },
                "vercel": {
                    "framework": "Other",
                    "output_directory": ".",
                    "notes": "Import a repo or upload as static (no build)."
                }
            },
            "files": {
                "entry": "index.html"
            }
        }
        _zip_dir(src, zip_path)
        _update(job_id, "done", "Export ZIP generated", file_path=zip_path, manifest=manifest)
    except Exception as e:
        _update(job_id, "failed", f"Export error: {e}")
