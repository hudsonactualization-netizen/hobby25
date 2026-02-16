import os, re, json, sqlite3, pathlib, datetime, uuid
from typing import Dict, Any, Tuple, Optional

GENERATED_ROOT = pathlib.Path("data") / "generated_sites"
PUBLISHED_ROOT = pathlib.Path("data") / "published_sites"

def _now():
    return datetime.datetime.utcnow().isoformat() + "Z"

def slugify(name: str) -> str:
    s = (name or "").strip().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s or "site"

def _unique_slug(base: str) -> str:
    # stable enough while staying human-readable
    suffix = str(uuid.uuid4())[:6]
    return f"{base}-{suffix}"

def package_features(package_id: str) -> Dict[str, Any]:
    pid = (package_id or "").strip().lower()
    return {
        "catalog": pid in ("standard", "premium"),
        "gallery": pid in ("standard", "premium"),
        "reviews": pid in ("standard", "premium"),
        "theme": "luxe_minimal" if pid in ("premium",) else "clean_modern",
        "package_id": pid,
    }

def generate_site_index(business_name: str, whatsapp: str, notes: str, features: Dict[str, Any]) -> Tuple[str, pathlib.Path]:
    GENERATED_ROOT.mkdir(parents=True, exist_ok=True)
    base = slugify(business_name)
    slug = _unique_slug(base)
    out_dir = GENERATED_ROOT / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    index = out_dir / "index.html"

    # Basic modern single-file site (works even without theme templates)
    wa = (whatsapp or "").strip()
    wa_num = wa.replace("+","").replace(" ","")
    headline = business_name.strip() or "Your Business"
    sub = (notes or "").strip()[:220]

    blocks = []
    blocks.append(f"""<section class="hero">
      <div class="wrap">
        <div class="badge">GrowBiz Online • {features.get('package_id','')}</div>
        <h1>{headline}</h1>
        <p class="sub">{sub or "Modern website + WhatsApp ordering."}</p>
        <div class="cta">
          <a class="btn" href="https://wa.me/{wa_num}?text=Hello%20{headline}%2C%20I%20want%20to%20book%20or%20order">WhatsApp: Order / Book</a>
          <a class="btn ghost" href="#services">View Services</a>
        </div>
      </div>
    </section>""")

    blocks.append("""<section id="services"><div class="wrap"><h2>Services</h2>
      <div class="grid">
        <div class="card"><h3>Service 1</h3><p>Describe your main offer.</p><div class="price">From KES …</div></div>
        <div class="card"><h3>Service 2</h3><p>Describe your second offer.</p><div class="price">From KES …</div></div>
        <div class="card"><h3>Service 3</h3><p>Describe your third offer.</p><div class="price">From KES …</div></div>
      </div></div></section>""")

    if features.get("catalog"):
        blocks.append("""<section id="catalog"><div class="wrap"><h2>Catalog</h2>
          <p class="muted">Prices + Order/Book buttons can be managed from the admin catalog.</p>
          <div class="grid">
            <div class="card"><h3>Item A</h3><p>Starter item</p><div class="price">KES …</div></div>
            <div class="card"><h3>Item B</h3><p>Starter item</p><div class="price">KES …</div></div>
            <div class="card"><h3>Item C</h3><p>Starter item</p><div class="price">KES …</div></div>
          </div></div></section>""")

    if features.get("gallery"):
        blocks.append("""<section id="gallery"><div class="wrap"><h2>Gallery</h2>
          <p class="muted">Add photos of your work to build trust.</p>
          <div class="grid gallery">
            <div class="ph"></div><div class="ph"></div><div class="ph"></div><div class="ph"></div><div class="ph"></div><div class="ph"></div>
          </div></div></section>""")

    if features.get("reviews"):
        blocks.append("""<section id="reviews"><div class="wrap"><h2>Reviews</h2>
          <div class="grid">
            <div class="card"><p>“Great service.”</p><div class="muted">— Customer</div></div>
            <div class="card"><p>“Fast & professional.”</p><div class="muted">— Customer</div></div>
            <div class="card"><p>“Highly recommend.”</p><div class="muted">— Customer</div></div>
          </div></div></section>""")

    blocks.append(f"""<footer><div class="wrap">
      <div class="footgrid">
        <div><b>{headline}</b><div class="muted">Powered by GrowBiz Online</div></div>
        <div class="muted">WhatsApp: {wa}</div>
        <div><a class="btn small" href="https://wa.me/{wa_num}?text=Hello%20{headline}%2C%20I%20want%20to%20book%20or%20order">Chat</a></div>
      </div>
    </div></footer>""")

    css = """<style>
:root{--bg:#0b1220;--card:#0f1a33;--text:#e8eefc;--muted:#b5c2e6;--accent:#6ee7ff;--line:rgba(255,255,255,.12)}
*{box-sizing:border-box}body{margin:0;font-family:ui-sans-serif,system-ui,-apple-system,Segoe UI,Roboto,Arial;background:linear-gradient(180deg,#050814,#0b1220);color:var(--text)}
a{color:inherit;text-decoration:none}.wrap{max-width:1020px;margin:0 auto;padding:26px}
.hero{padding:40px 0 10px}.badge{display:inline-block;background:rgba(110,231,255,.12);border:1px solid rgba(110,231,255,.25);padding:6px 12px;border-radius:999px;color:var(--accent);font-size:12px}
h1{font-size:44px;line-height:1.05;margin:12px 0 8px}h2{font-size:28px;margin:0 0 12px}
.sub{color:var(--muted);max-width:720px;font-size:16px;line-height:1.5}
.cta{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
.btn{display:inline-block;background:var(--accent);color:#071018;padding:12px 16px;border-radius:14px;font-weight:700}
.btn.ghost{background:transparent;border:1px solid var(--line);color:var(--text)}
.btn.small{padding:10px 12px;border-radius:12px}
section{padding:16px 0}
.grid{display:grid;grid-template-columns:1fr;gap:12px}
@media(min-width:840px){.grid{grid-template-columns:repeat(3,1fr)}}
.card{background:rgba(255,255,255,.04);border:1px solid var(--line);border-radius:18px;padding:14px}
.price{margin-top:10px;color:var(--accent);font-weight:800}
.muted{color:var(--muted)}
.gallery .ph{height:120px;border-radius:16px;border:1px dashed rgba(255,255,255,.2);background:rgba(255,255,255,.03)}
footer{padding:22px 0;border-top:1px solid var(--line);margin-top:18px}
.footgrid{display:grid;grid-template-columns:1fr;gap:10px}
@media(min-width:720px){.footgrid{grid-template-columns:1fr 1fr auto;align-items:center}}
</style>"""

    meta = f"""<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{headline}</title>
<meta name="description" content="{sub or headline}">
<meta property="og:title" content="{headline}">
<meta property="og:description" content="{sub or headline}">
"""

    html = f"""<!doctype html><html><head>{meta}{css}</head><body>{''.join(blocks)}</body></html>"""
    index.write_text(html, encoding="utf-8")

    # Save small meta file for automation/debugging
    (out_dir/"site_meta.json").write_text(json.dumps({
        "slug": slug,
        "business_name": business_name,
        "whatsapp": whatsapp,
        "features": features,
        "created_at_utc": _now()
    }, indent=2), encoding="utf-8")

    return slug, index

def _ensure_publish_jobs_table(con: sqlite3.Connection):
    # If table already exists, no-op. Otherwise create a minimal compatible table.
    cur = con.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='publish_jobs'")
    if cur.fetchone():
        return
    cur.execute("""CREATE TABLE publish_jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        site_slug TEXT,
        source_path TEXT,
        target TEXT,
        custom_domain TEXT,
        business_name TEXT,
        client_token TEXT,
        status TEXT,
        status_detail TEXT,
        error_detail TEXT,
        created_at_utc TEXT,
        updated_at_utc TEXT
    )""")
    con.commit()

def _table_columns(con: sqlite3.Connection, table: str):
    cur = con.cursor()
    cur.execute(f"PRAGMA table_info({table})")
    return [r[1] for r in cur.fetchall()]

def queue_publish_job(db_path: str, site_slug: str, source_path: str, business_name: str, client_token: Optional[str]=None, target: str="subdomain") -> int:
    con = sqlite3.connect(db_path)
    try:
        _ensure_publish_jobs_table(con)
        cols = _table_columns(con, "publish_jobs")
        now = _now()
        row = {
            "site_slug": site_slug,
            "source_path": source_path,
            "target": target,
            "custom_domain": "",
            "business_name": business_name,
            "client_token": client_token or "",
            "status": "queued",
            "status_detail": "Queued automatically from package request",
            "error_detail": "",
            "created_at_utc": now,
            "updated_at_utc": now
        }
        use_cols = [c for c in cols if c in row]
        placeholders = ",".join(["?"] * len(use_cols))
        sql = f"INSERT INTO publish_jobs ({','.join(use_cols)}) VALUES ({placeholders})"
        con.execute(sql, [row[c] for c in use_cols])
        con.commit()
        job_id = con.execute("SELECT last_insert_rowid()").fetchone()[0]
        return int(job_id)
    finally:
        con.close()

def add_audit_event(db_path: str, actor: str, action: str, detail: str):
    # Best-effort: if audit table exists, write; else ignore.
    con = sqlite3.connect(db_path)
    try:
        cur = con.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='audit_log'")
        if not cur.fetchone():
            return
        cols = _table_columns(con, "audit_log")
        now = _now()
        row = {
            "actor": actor,
            "action": action,
            "detail": detail,
            "created_at_utc": now
        }
        use_cols = [c for c in cols if c in row]
        if not use_cols:
            return
        placeholders = ",".join(["?"] * len(use_cols))
        sql = f"INSERT INTO audit_log ({','.join(use_cols)}) VALUES ({placeholders})"
        con.execute(sql, [row[c] for c in use_cols])
        con.commit()
    finally:
        con.close()

def fulfill_package_request(package_id: str, business_name: str, whatsapp: str, notes: str, db_path: str, actor: str="system") -> Dict[str, Any]:
    features = package_features(package_id)
    slug, index_path = generate_site_index(business_name, whatsapp, notes, features)
    job_id = queue_publish_job(db_path=db_path, site_slug=slug, source_path=str(index_path), business_name=business_name, client_token=None, target="subdomain")
    add_audit_event(db_path, actor, "AUTO_FULFILL", f"package={package_id} slug={slug} job={job_id}")
    return {"slug": slug, "job_id": job_id, "source_path": str(index_path), "features": features}
