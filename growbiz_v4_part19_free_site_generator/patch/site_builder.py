import os, json, re, zipfile, pathlib, datetime
from jinja2 import Environment, FileSystemLoader, select_autoescape

def utc_now_z():
    return datetime.datetime.utcnow().isoformat() + "Z"

def slugify(s: str) -> str:
    s = (s or "").strip().lower()
    s = re.sub(r"[^a-z0-9\s-]", "", s)
    s = re.sub(r"\s+", "-", s)
    s = re.sub(r"-+", "-", s).strip("-")
    return s or "site"

def ensure_dir(p: pathlib.Path):
    p.mkdir(parents=True, exist_ok=True)
    return p

def build_whatsapp_link(phone_or_whatsapp: str, text: str):
    val = (phone_or_whatsapp or "").strip()
    if val.startswith("http://") or val.startswith("https://"):
        return val
    digits = re.sub(r"[^0-9]", "", val)
    if digits.startswith("0") and len(digits) >= 10:
        digits = "254" + digits[1:]
    msg = re.sub(r"\s+", "%20", (text or "Hi, I want to book/order").strip())
    return f"https://wa.me/{digits}?text={msg}" if digits else ""

def render_site(app_root: str, theme_id: str, context: dict) -> str:
    templates_dir = os.path.join(app_root, "templates")
    env = Environment(
        loader=FileSystemLoader(templates_dir),
        autoescape=select_autoescape(["html","xml"])
    )
    tpl_name = f"site_{theme_id}.html"
    tpl = env.get_template(tpl_name)
    return tpl.render(**context)

def write_site_bundle(output_root: str, site_slug: str, html: str) -> dict:
    out_dir = ensure_dir(pathlib.Path(output_root) / site_slug)
    index_path = out_dir / "index.html"
    index_path.write_text(html, encoding="utf-8")
    zip_path = pathlib.Path(output_root) / f"{site_slug}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(index_path, arcname="index.html")
    return {"dir": str(out_dir), "index": str(index_path), "zip": str(zip_path)}

def build_site_from_form(app_root: str, theme: dict, form: dict) -> dict:
    business_name = form.get("business_name","").strip() or "My Business"
    site_slug = slugify(business_name) + "-" + (form.get("token","")[:6] or "demo")
    wa = form.get("whatsapp","").strip() or form.get("phone","").strip()
    whatsapp_link = build_whatsapp_link(wa, "Hi, I want to book/order")

    catalog = json.loads(form.get("catalog_json","{}") or "{}")
    gallery = json.loads(form.get("gallery_json","{}") or "{}")
    catalog.setdefault("enabled", True)
    catalog.setdefault("title", "Catalog")
    catalog.setdefault("subtitle", "Order via WhatsApp in seconds.")
    catalog.setdefault("items", [])
    gallery.setdefault("enabled", True)
    gallery.setdefault("images", [])

    services = form.get("services") or [
        {"name":"Service 1", "price":"", "desc":"", "whatsapp_link":""},
        {"name":"Service 2", "price":"", "desc":"", "whatsapp_link":""},
        {"name":"Service 3", "price":"", "desc":"", "whatsapp_link":""},
    ]

    business = {
        "business_name": business_name,
        "tagline": form.get("tagline","Modern, clean, customer-first.").strip(),
        "headline": form.get("headline","Look sharp. Feel confident.").strip(),
        "subheadline": form.get("subheadline","Premium service with fast WhatsApp booking.").strip(),
        "badge_text": "Free website",
        "sla_text": "Fast reply on WhatsApp",
        "location_short": form.get("location_short","Kenya").strip(),
        "location_hint": "Tap WhatsApp to book or order. Use Google Maps for directions.",
        "hours": form.get("hours","Mon–Sat: 9am–8pm").strip(),
        "whatsapp_link": whatsapp_link,
        "phone": form.get("phone","").strip(),
        "address": form.get("address","").strip(),
        "hero_image_url": form.get("hero_image_url","").strip(),
        "map_embed_url": form.get("map_embed_url","").strip(),
        "directions_link": form.get("directions_link","").strip(),
        "google_review_link": form.get("google_review_link","").strip(),
        "powered_by": "GrowBiz",
        "services": services,
        "bullets": ["Fast WhatsApp booking", "Clear pricing", "Great service"],
    }

    reviews = {"items":[
        {"name":"Customer", "text":"Great service. Highly recommend.", "meta":"Review"},
        {"name":"Customer", "text":"Fast response on WhatsApp.", "meta":"Review"},
        {"name":"Customer", "text":"Clean and professional.", "meta":"Review"},
    ]}

    meta = {
        "lang":"en",
        "title": f"{business_name} — {business['tagline']}",
        "description": "Book on WhatsApp, view services/catalog, and get directions.",
        "og_title": business_name,
        "og_description": "WhatsApp booking · Services · Location",
        "og_url": "",
        "og_image": "",
        "schema_json": json.dumps({
            "@context":"https://schema.org",
            "@type":"LocalBusiness",
            "name": business_name,
            "telephone": business.get("phone",""),
            "address": business.get("address",""),
        }),
    }

    context = {"theme": theme, "business": business, "catalog": catalog, "gallery": gallery, "reviews": reviews, "meta": meta}
    return {"site_slug": site_slug, "context": context}
