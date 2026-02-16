import re, sys, pathlib

APP = pathlib.Path.cwd() / "app.py"
if not APP.exists():
    print("ERROR: app.py not found. Run from ~/growbiz_v3_stitched_demo/app")
    sys.exit(1)

s = APP.read_text(encoding="utf-8")
if "/free/site/start" in s:
    print("OK: Part 19 routes already present.")
    sys.exit(0)

# Ensure Flask imports
m = re.search(r"^from\s+flask\s+import\s+([^\n]+)$", s, flags=re.M)
if m:
    imp = m.group(1)
    want = ["request","render_template","send_file"]
    to_add = [w for w in want if w not in imp]
    if to_add:
        new_imp = imp.strip() + ", " + ", ".join(to_add)
        s = s[:m.start(1)] + new_imp + s[m.end(1):]

# Ensure local imports
if "import site_builder" not in s:
    # insert after existing local imports if possible
    if "import theme_loader" in s:
        s = s.replace("import theme_loader", "import theme_loader\nimport site_builder", 1)
    else:
        s = re.sub(r"(from\s+flask\s+import[^\n]+\n)", r"\1import theme_loader\nimport site_builder\n", s, count=1)

# Add pathlib import if missing
if re.search(r"^\s*import\s+pathlib\s*$", s, flags=re.M) is None:
    s = re.sub(r"(import\s+site_builder\s*\n)", r"\1import pathlib\n", s, count=1)

ROUTES = r'''
# ---------------- Part 19: Free Website Generator (Theme Choice) ----------------
@app.route("/free/site/start")
def free_site_start():
    return render_template("free_site/start.html")

@app.route("/free/site/form")
def free_site_form():
    theme_id = request.args.get("theme","luxe_minimal")
    theme_loader.load_theme(theme_id)
    return render_template("free_site/form.html", theme_id=theme_id)

def _parse_catalog_text(txt: str):
    items = []
    for line in (txt or "").splitlines():
        line = line.strip()
        if not line:
            continue
        parts = [p.strip() for p in line.split("|")]
        name = parts[0] if len(parts) > 0 else ""
        price = parts[1] if len(parts) > 1 else ""
        desc = parts[2] if len(parts) > 2 else ""
        if name:
            items.append({"name": name, "price": price, "desc": desc, "image_url":"", "whatsapp_link":"", "cta":"Order Now"})
    return items[:12]

@app.route("/free/site/preview", methods=["POST"])
def free_site_preview():
    import uuid, json
    theme_id = request.form.get("theme_id","luxe_minimal")
    theme = theme_loader.load_theme(theme_id)

    token = request.form.get("token") or uuid.uuid4().hex[:16]
    catalog_items = _parse_catalog_text(request.form.get("catalog_text",""))
    catalog = {"enabled": bool(catalog_items), "title":"Catalog", "subtitle":"Order via WhatsApp in seconds.", "items": catalog_items}
    gallery = {"enabled": False, "images": []}

    form = {
        "token": token,
        "business_name": request.form.get("business_name",""),
        "whatsapp": request.form.get("whatsapp",""),
        "location_short": request.form.get("location_short",""),
        "hours": request.form.get("hours",""),
        "headline": request.form.get("headline",""),
        "subheadline": request.form.get("subheadline",""),
        "tagline": "",
        "catalog_json": json.dumps(catalog),
        "gallery_json": json.dumps(gallery),
    }

    built = site_builder.build_site_from_form(str(pathlib.Path(__file__).resolve().parent), theme, form)

    # Render preview as static file (served via send_file)
    html = site_builder.render_site(str(pathlib.Path(__file__).resolve().parent), theme_id, built["context"])
    out_root = str(pathlib.Path("data") / "generated_previews")
    site_builder.write_site_bundle(out_root, f"preview-{token}", html)
    preview_url = f"/free/site/preview_view/{token}"

    payload = {**form, "theme_id": theme_id}
    return render_template("free_site/confirm.html", preview_url=preview_url, payload=payload)

@app.route("/free/site/preview_view/<key>")
def free_site_preview_view(key):
    p = pathlib.Path("data") / "generated_previews" / f"preview-{key}" / "index.html"
    if not p.exists():
        return "Not Found", 404
    return send_file(str(p))

@app.route("/free/site/generate", methods=["POST"])
def free_site_generate():
    import uuid, json
    theme_id = request.form.get("theme_id","luxe_minimal")
    theme = theme_loader.load_theme(theme_id)
    token = request.form.get("token") or uuid.uuid4().hex[:16]

    form = dict(request.form)
    built = site_builder.build_site_from_form(str(pathlib.Path(__file__).resolve().parent), theme, form)
    html = site_builder.render_site(str(pathlib.Path(__file__).resolve().parent), theme_id, built["context"])

    out_root = str(pathlib.Path("data") / "generated_sites")
    bundle = site_builder.write_site_bundle(out_root, built["site_slug"], html)

    download_url = f"/free/site/download/{built['site_slug']}"
    preview_url = f"/free/site/preview_view/{token}"
    return render_template("free_site/done.html", download_url=download_url, preview_url=preview_url)

@app.route("/free/site/download/<slug>")
def free_site_download(slug):
    p = pathlib.Path("data") / "generated_sites" / f"{slug}.zip"
    if not p.exists():
        return "Not Found", 404
    return send_file(str(p), as_attachment=True, download_name=f"{slug}.zip")
# ---------------- End Part 19 ----------------
'''

m2 = re.search(r'\nif\s+__name__\s*==\s*[\'"]__main__[\'"]\s*:\s*\n', s)
if m2:
    s = s[:m2.start()] + "\n" + ROUTES + "\n" + s[m2.start():]
else:
    s = s.rstrip() + "\n\n" + ROUTES + "\n"

APP.write_text(s, encoding="utf-8")
print("OK: Added Part 19 free site generator routes.")
