import pathlib, shutil, json
import publish_registry

PUBLISHED_ROOT = pathlib.Path("data") / "published_sites"

def _load_public_base_url() -> str:
    try:
        cfg = json.load(open("config.json","r",encoding="utf-8"))
        return (cfg.get("public_base_url") or "").rstrip("/")
    except Exception:
        return ""

def _safe_mkdir(p: pathlib.Path):
    p.mkdir(parents=True, exist_ok=True)
    return p

def publish_subdomain_job(con, job: dict) -> dict:
    '''
    Part 20.2: 'subdomain' publisher (local static publish).
    - Copies the generated index.html into data/published_sites/<slug>/index.html
    - Marks the job 'live' with a link a client can open.
    '''
    job_id = int(job["id"])
    slug = job["site_slug"]
    source_path = (job["source_path"] or "").strip()
    publish_registry.update_status(con, job_id, "publishing", "Publishing to GrowBiz subdomain...")

    src = pathlib.Path(source_path)
    if src.is_dir():
        idx = src / "index.html"
    elif src.name.lower().endswith(".zip"):
        publish_registry.update_status(con, job_id, "failed", "Source is a ZIP. Use index.html path for Part 20.2.", "ZIP source not supported in 20.2")
        return publish_registry.get_job(con, job_id) or job
    else:
        idx = src

    if not idx.exists():
        publish_registry.update_status(con, job_id, "failed", f"Missing source file: {idx}", f"FileNotFoundError: {idx}")
        return publish_registry.get_job(con, job_id) or job

    out_dir = _safe_mkdir(PUBLISHED_ROOT / slug)
    out_idx = out_dir / "index.html"
    try:
        shutil.copyfile(str(idx), str(out_idx))
    except Exception as e:
        publish_registry.update_status(con, job_id, "failed", "Failed to publish (copy error).", repr(e))
        return publish_registry.get_job(con, job_id) or job

    public_base = _load_public_base_url()
    local_path = f"/pub/{slug}/"
    full = f"{public_base}{local_path}" if public_base else f"http://127.0.0.1:5700{local_path}"
    publish_registry.update_status(con, job_id, "live", f"Live: {full}", "")
    return publish_registry.get_job(con, job_id) or job

def process_publish_queue(con, limit: int=5) -> int:
    '''
    Processes queued jobs. Currently only handles target=='subdomain'.
    Returns number processed.
    '''
    jobs = publish_registry.list_jobs(con, limit=200, status="queued")
    processed = 0
    for j in jobs:
        if processed >= limit:
            break
        target = (j.get("target") or "").strip()
        if target != "subdomain":
            continue
        publish_subdomain_job(con, j)
        processed += 1
    return processed
