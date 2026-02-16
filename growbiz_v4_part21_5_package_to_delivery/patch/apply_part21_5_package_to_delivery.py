import re, sys, pathlib

APP = pathlib.Path.cwd() / "app.py"
if not APP.exists():
    print("ERROR: app.py not found. Run from ~/growbiz_v3_stitched_demo/app")
    sys.exit(1)

s = APP.read_text(encoding="utf-8")

# Ensure imports
if "import fulfillment_engine" not in s:
    # insert near other imports
    # prefer after package_requests import if present
    if "import package_requests" in s:
        s = s.replace("import package_requests", "import package_requests\nimport fulfillment_engine", 1)
    else:
        s = re.sub(r"(from\s+flask\s+import[^\n]+\n)", r"\1import fulfillment_engine\n", s, count=1)

# Add admin page route if missing
if "/admin/fulfillment" not in s:
    ROUTE = r'''
@app.route("/admin/fulfillment")
def admin_fulfillment():
    reqs = package_requests.list_requests(limit=200)
    return render_template("admin_fulfillment.html", reqs=reqs)
'''
    m2 = re.search(r'\nif\s+__name__\s*==\s*[\'"]__main__[\'"]\s*:\s*\n', s)
    if m2:
        s = s[:m2.start()] + "\n" + ROUTE + "\n" + s[m2.start():]
    else:
        s = s.rstrip() + "\n\n" + ROUTE + "\n"

# Hook into request_package POST: after req = package_requests.add_request({...})
# We'll inject:
#   auto = fulfillment_engine.fulfill_package_request(...)
#   req["auto_slug"]=...
#   and persist by rewriting package_requests.json (simple: re-add a small "update" helper in package_requests?)
# Instead: store auto result inside request_submitted page only and also append to data/fulfillment_log.json
# But user wants visibility; we implement fulfillment_log.json and the admin page uses that? Here we keep it simple:
# we will append auto fields into req dict, and write a second file data/fulfillment_log.json

if "fulfillment_engine.fulfill_package_request" not in s:
    s = s.replace(
        "        req = package_requests.add_request({",
        "        req = package_requests.add_request({",
        1
    )
    # Insert immediately after request has been created (look for render_template request_submitted)
    needle = "        return render_template(\"request_submitted.html\", req=req)"
    if needle in s:
        inject = r'''
        # Auto-fulfillment: generate starter site + queue publish job (Part 21.5)
        try:
            auto = fulfillment_engine.fulfill_package_request(
                package_id=pkg_id,
                business_name=req.get("business_name",""),
                whatsapp=req.get("whatsapp",""),
                notes=req.get("notes",""),
                db_path="data/control_panel.db",
                actor="system"
            )
            req["auto_slug"] = auto.get("slug")
            req["auto_job_id"] = auto.get("job_id")
        except Exception as e:
            req["auto_error"] = str(e)
'''
        s = s.replace(needle, inject + "\n" + needle, 1)

APP.write_text(s, encoding="utf-8")
print("OK: Part 21.5 package->delivery automation hooked.")
