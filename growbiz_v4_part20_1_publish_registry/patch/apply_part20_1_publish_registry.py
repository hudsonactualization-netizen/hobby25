import re, sys, pathlib

APP = pathlib.Path.cwd() / "app.py"
if not APP.exists():
    print("ERROR: app.py not found. Run from ~/growbiz_v3_stitched_demo/app")
    sys.exit(1)

s = APP.read_text(encoding="utf-8")
if "/admin/publish/jobs" in s:
    print("OK: Part 20.1 routes already present.")
    sys.exit(0)

# Ensure imports
m = re.search(r"^from\s+flask\s+import\s+([^\n]+)$", s, flags=re.M)
if m:
    imp = m.group(1)
    want = ["request","render_template","redirect","url_for"]
    to_add = [w for w in want if w not in imp]
    if to_add:
        new_imp = imp.strip() + ", " + ", ".join(to_add)
        s = s[:m.start(1)] + new_imp + s[m.end(1):]

# Insert publish_registry import near other local imports
if "import publish_registry" not in s:
    if "import site_builder" in s:
        s = s.replace("import site_builder", "import site_builder\nimport publish_registry", 1)
    else:
        s = re.sub(r"(from\s+flask\s+import[^\n]+\n)", r"\1import publish_registry\n", s, count=1)

# Ensure pathlib import
if re.search(r"^\s*import\s+pathlib\s*$", s, flags=re.M) is None:
    s = re.sub(r"(import\s+publish_registry\s*\n)", r"\1import pathlib\n", s, count=1)

ROUTES = r'''
# ---------------- Part 20.1: Publish Registry ----------------
@app.route("/admin/publish/jobs")
def admin_publish_jobs():
    # reuse existing admin auth: if you have /admin/login, it will redirect when not logged in
    status_filter = request.args.get("status","").strip()
    con = get_db()
    jobs = publish_registry.list_jobs(con, limit=80, status=status_filter)
    con.close()
    return render_template("admin_publish_jobs.html", jobs=jobs, status_filter=status_filter)

@app.route("/admin/publish/job/<int:job_id>")
def admin_publish_job_detail(job_id):
    con = get_db()
    job = publish_registry.get_job(con, job_id)
    con.close()
    if not job:
        return "Not Found", 404
    return render_template("admin_publish_job_detail.html", job=job)

@app.route("/admin/publish/job/<int:job_id>/update", methods=["POST"])
def admin_publish_job_update(job_id):
    status = request.form.get("status","").strip() or "queued"
    detail = request.form.get("detail","").strip()
    last_error = request.form.get("last_error","").strip()
    con = get_db()
    publish_registry.update_status(con, job_id, status=status, detail=detail, last_error=last_error)
    con.close()
    return redirect(url_for("admin_publish_job_detail", job_id=job_id))

@app.route("/admin/publish/queue", methods=["POST"])
def admin_publish_queue():
    # queue a publish job for an existing generated site slug
    site_slug = request.form.get("site_slug","").strip()
    source_path = request.form.get("source_path","").strip()
    business_name = request.form.get("business_name","").strip()
    client_token = request.form.get("client_token","").strip() or None
    target = request.form.get("target","subdomain").strip()
    custom_domain = request.form.get("custom_domain","").strip()
    if not site_slug or not source_path:
        return "Missing site_slug or source_path", 400
    con = get_db()
    job_id = publish_registry.create_job(con, created_by="admin", site_slug=site_slug, source_path=source_path,
                                        target=target, client_token=client_token, business_name=business_name,
                                        custom_domain=custom_domain)
    con.close()
    return redirect(url_for("admin_publish_job_detail", job_id=job_id))

@app.route("/c/<token>/publish")
def client_publish_status(token):
    con = get_db()
    jobs = publish_registry.list_jobs_for_client(con, token, limit=25)
    con.close()
    return render_template("client_publish_status.html", token=token, jobs=jobs)
# ---------------- End Part 20.1 ----------------
'''

# Insert routes before __main__
m2 = re.search(r'\nif\s+__name__\s*==\s*[\'"]__main__[\'"]\s*:\s*\n', s)
if m2:
    s = s[:m2.start()] + "\n" + ROUTES + "\n" + s[m2.start():]
else:
    s = s.rstrip() + "\n\n" + ROUTES + "\n"

APP.write_text(s, encoding="utf-8")
print("OK: Added Part 20.1 publish registry routes.")
