import re, sys, pathlib, json

APP = pathlib.Path.cwd() / "app.py"
if not APP.exists():
    print("ERROR: app.py not found. Run from ~/growbiz_v3_stitched_demo/app")
    sys.exit(1)

s = APP.read_text(encoding="utf-8")

if "/admin/theme/preview" in s:
    print("OK: Preview route already present.")
    sys.exit(0)

# Ensure imports
def ensure_import(line, needle):
    return needle in line

if "import theme_loader" not in s:
    s = re.sub(r"(from\s+flask\s+import[^\n]+\n)", r"\1import theme_loader\nimport quality_validator\n", s, count=1)
else:
    if "import quality_validator" not in s:
        s = re.sub(r"(import\s+theme_loader\s*\n)", r"\1import quality_validator\n", s, count=1)

# Ensure render_template imported (most builds already have it)
if re.search(r"from\s+flask\s+import\s+.*render_template", s) is None:
    s = re.sub(r"from\s+flask\s+import\s+([^\n]+)",
               lambda m: m.group(0) + ", render_template" if "render_template" not in m.group(1) else m.group(0),
               s, count=1)

ROUTE = r'''
# ---------------- ThemePack v1: Admin Preview ----------------
@app.route("/admin/theme/preview")
def admin_theme_preview():
    # basic protection: require admin login if your build has it; otherwise this is dev-only
    theme_id = request.args.get("theme", "luxe_minimal")
    theme = theme_loader.load_theme(theme_id)

    business = {
        "business_name": request.args.get("name","Amigos Kinyozi & Nailbar"),
        "tagline": "Modern, clean, and customer-first.",
        "headline": "Look sharp. Feel confident.",
        "subheadline": "Premium service with transparent pricing and fast booking.",
        "badge_text": "Open today",
        "sla_text": "Reply within 1 hour",
        "location_short": request.args.get("loc","Nairobi"),
        "location_hint": "Find us on Google Maps and get directions in one tap.",
        "hours": "Mon–Sat: 9am–8pm · Sun: 11am–6pm",
        "whatsapp_link": request.args.get("wa","https://wa.me/254700000000?text=Hi%20I%20want%20to%20book"),
        "hero_image_url": request.args.get("hero",""),
        "map_embed_url": request.args.get("map",""),
        "directions_link": request.args.get("dir",""),
        "google_review_link": request.args.get("rev",""),
        "address": request.args.get("addr",""),
        "phone": request.args.get("phone",""),
        "powered_by": "GrowBiz",
        "services": [
            {"name":"Haircut", "price":"KES 300", "desc":"Clean fade, sharp lineup.", "whatsapp_link": ""},
            {"name":"Beard Trim", "price":"KES 200", "desc":"Shape + finish.", "whatsapp_link": ""},
            {"name":"Nails", "price":"KES 500", "desc":"Classic + gel options.", "whatsapp_link": ""},
        ],
        "bullets": ["Fast WhatsApp booking", "Clear pricing", "Great location"],
    }

    catalog = {
        "enabled": True,
        "title":"Catalog",
        "subtitle":"Order via WhatsApp in seconds.",
        "items":[
            {"name":"Beard Dye", "price":"KES 500", "desc":"Natural look, clean finish.", "image_url":"", "whatsapp_link":"", "cta":"Order Now"},
            {"name":"Premium Fade", "price":"KES 600", "desc":"High detail fade + lineup.", "image_url":"", "whatsapp_link":"", "cta":"Book Now"},
            {"name":"Manicure", "price":"KES 700", "desc":"Clean, polished, durable.", "image_url":"", "whatsapp_link":"", "cta":"Book Now"},
        ]
    }

    gallery = {"enabled": True, "images":[{"url":"", "alt":"Work sample"},{"url":"", "alt":"Work sample"},{"url":"", "alt":"Work sample"},{"url":"", "alt":"Work sample"},{"url":"", "alt":"Work sample"},{"url":"", "alt":"Work sample"}]}
    reviews = {"items":[{"name":"Kevin M.", "text":"Fast service and clean shop. Highly recommend.", "meta":"Google review"},
                        {"name":"Amina S.", "text":"Loved the nails. Very professional.", "meta":"Local Guide"},
                        {"name":"Brian O.", "text":"Great fade. I’ll be back.", "meta":"Repeat customer"}]}

    meta = {
        "lang":"en",
        "title": f"{business['business_name']} — {business['tagline']}",
        "description": "Book on WhatsApp, view services, and get directions.",
        "og_title": f"{business['business_name']}",
        "og_description":"WhatsApp booking · Services · Location",
        "og_url": request.url,
        "og_image":"",
        "schema_json": json.dumps({
            "@context":"https://schema.org",
            "@type":"LocalBusiness",
            "name": business["business_name"],
            "telephone": business["phone"],
            "address": business["address"],
            "url": request.url,
        })
    }

    quality_validator.validate_context(meta, business, theme)
    tpl = f"site_{theme_id}.html"
    return render_template(tpl, theme=theme, business=business, catalog=catalog, gallery=gallery, reviews=reviews, meta=meta)
# ---------------- End ThemePack v1 ----------------
'''

m = re.search(r'\nif\s+__name__\s*==\s*[\'"]__main__[\'"]\s*:\s*\n', s)
if m:
    s = s[:m.start()] + "\n" + ROUTE + "\n" + s[m.start():]
else:
    s = s.rstrip() + "\n\n" + ROUTE + "\n"

APP.write_text(s, encoding="utf-8")
print("OK: Added /admin/theme/preview route.")
