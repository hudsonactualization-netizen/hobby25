import re, sys, pathlib

APP = pathlib.Path.cwd() / "app.py"
if not APP.exists():
    print("ERROR: app.py not found. Run from ~/growbiz_v3_stitched_demo/app")
    sys.exit(1)

s = APP.read_text(encoding="utf-8")
if "/admin/publish/run_once" in s or "/pub/<slug>/" in s:
    print("OK: Part 20.2 routes already present.")
    sys.exit(0)

m = re.search(r"^from\s+flask\s+import\s+([^\n]+)$", s, flags=re.M)
if m:
    imp = m.group(1)
    want = ["request","render_template","redirect","url_for","send_file"]
    to_add = [w for w in want if w not in imp]
    if to_add:
        new_imp = imp.strip() + ", " + ", ".join(to_add)
        s = s[:m.start(1)] + new_imp + s[m.end(1):]

if "import publish_engine" not in s:
    if "import publish_registry" in s:
        s = s.replace("import publish_registry", "import publish_registry\nimport publish_engine", 1)
    else:
        s = re.sub(r"(from\s+flask\s+import[^\n]+\n)", r"\1import publish_engine\n", s, count=1)

if re.search(r"^\s*import\s+pathlib\s*$", s, flags=re.M) is None:
    s = re.sub(r"(import\s+publish_engine\s*\n)", r"\1import pathlib\n", s, count=1)

ROUTES = r'''
# ---------------- Part 20.2: Subdomain Auto-Publish (local publish) ----------------
@app.route("/admin/publish/run")
def admin_publish_run():
    return render_template("admin_publish_run.html")

@app.route("/admin/publish/run_once", methods=["POST"])
def admin_publish_run_once():
    con = get_db()
    publish_engine.process_publish_queue(con, limit=10)
    con.close()
    return redirect(url_for("admin_publish_jobs"))

@app.route("/pub/<slug>/")
def published_site(slug):
    p = pathlib.Path("data") / "published_sites" / slug / "index.html"
    if not p.exists():
        return "Not Found", 404
    return send_file(str(p))
# ---------------- End Part 20.2 ----------------
'''

m2 = re.search(r'\nif\s+__name__\s*==\s*[\'"]__main__[\'"]\s*:\s*\n', s)
if m2:
    s = s[:m2.start()] + "\n" + ROUTES + "\n" + s[m2.start():]
else:
    s = s.rstrip() + "\n\n" + ROUTES + "\n"

APP.write_text(s, encoding="utf-8")
print("OK: Added Part 20.2 subdomain publish routes.")
