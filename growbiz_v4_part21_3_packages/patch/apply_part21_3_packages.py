import re, sys, pathlib, json

APP = pathlib.Path.cwd() / "app.py"
if not APP.exists():
    print("ERROR: app.py not found. Run from ~/growbiz_v3_stitched_demo/app")
    sys.exit(1)

s = APP.read_text(encoding="utf-8")

# Ensure imports for modules
if "import packages_engine" not in s:
    s = s.replace("import publish_engine", "import publish_engine\nimport packages_engine\nimport package_requests", 1)

# Ensure flask imports (request/render/redirect/url_for)
m = re.search(r"^from\s+flask\s+import\s+([^\n]+)$", s, flags=re.M)
if m:
    imp = m.group(1)
    want = ["request","render_template","redirect","url_for"]
    to_add = [w for w in want if w not in imp]
    if to_add:
        new_imp = imp.strip() + ", " + ", ".join(to_add)
        s = s[:m.start(1)] + new_imp + s[m.end(1):]

if "/pricing" in s and "/admin/packages" in s:
    print("OK: Part 21.3 routes already present.")
    APP.write_text(s, encoding="utf-8")
    sys.exit(0)

ROUTES = r'''
# ---------------- Part 21.3: Packages + Self-Serve Requests ----------------
@app.route("/pricing")
def pricing():
    pkgs = packages_engine.list_active()
    # reuse whatsapp link if app already has it in business context
    whatsapp_link = None
    try:
        # if app has a helper to build business dict, use it; else infer from config first client
        cfg = json.load(open("config.json","r",encoding="utf-8"))
        c0 = (cfg.get("clients") or [{}])[0]
        w = c0.get("contact_whatsapp") or ""
        if w:
            whatsapp_link = "https://wa.me/" + w.replace("+","")
    except Exception:
        pass
    return render_template("pricing.html", packages=pkgs, whatsapp_link=whatsapp_link)

@app.route("/request/package/<pkg_id>", methods=["GET","POST"])
def request_package(pkg_id):
    pkg = packages_engine.get(pkg_id)
    if not pkg:
        return "Not Found", 404
    whatsapp_link = None
    try:
        cfg = json.load(open("config.json","r",encoding="utf-8"))
        c0 = (cfg.get("clients") or [{}])[0]
        w = c0.get("contact_whatsapp") or ""
        if w:
            whatsapp_link = "https://wa.me/" + w.replace("+","")
    except Exception:
        pass

    if request.method == "POST":
        req = package_requests.add_request({
            "package_id": pkg_id,
            "business_name": request.form.get("business_name","").strip(),
            "whatsapp": request.form.get("whatsapp","").strip(),
            "notes": request.form.get("notes","").strip()
        })
        return render_template("request_submitted.html", req=req)

    return render_template("request_package.html", pkg=pkg, whatsapp_link=whatsapp_link)

@app.route("/admin/packages")
def admin_packages():
    raw = packages_engine.PACKAGES_PATH.read_text(encoding="utf-8") if packages_engine.PACKAGES_PATH.exists() else None
    if not raw:
        packages_engine.load_packages()
        raw = packages_engine.PACKAGES_PATH.read_text(encoding="utf-8")
    return render_template("admin_packages.html", raw_json=raw, error=None)

@app.route("/admin/packages/save", methods=["POST"])
def admin_packages_save():
    raw = request.form.get("json","")
    try:
        doc = json.loads(raw)
        packages_engine.save_packages(doc)
        return redirect(url_for("admin_packages"))
    except Exception as e:
        return render_template("admin_packages.html", raw_json=raw, error=str(e))

@app.route("/admin/package-requests")
def admin_package_requests():
    reqs = package_requests.list_requests(limit=200)
    return render_template("admin_package_requests.html", reqs=reqs)
# ---------------- End Part 21.3 ----------------
'''

# Insert routes before __main__
m2 = re.search(r'\nif\s+__name__\s*==\s*[\'"]__main__[\'"]\s*:\s*\n', s)
if m2:
    s = s[:m2.start()] + "\n" + ROUTES + "\n" + s[m2.start():]
else:
    s = s.rstrip() + "\n\n" + ROUTES + "\n"

APP.write_text(s, encoding="utf-8")
print("OK: Part 21.3 packages added.")
