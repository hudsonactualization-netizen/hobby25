import re, sys, pathlib

APP = pathlib.Path.cwd() / "app.py"
if not APP.exists():
    print("ERROR: app.py not found. Run from ~/growbiz_v3_stitched_demo/app")
    sys.exit(1)

s = APP.read_text(encoding="utf-8")

# Add helper if missing
if "_list_generated_sites" not in s:
    helper = r'''
def _list_generated_sites():
    root = pathlib.Path("data") / "generated_sites"
    out = []
    if not root.exists():
        return out
    for p in sorted(root.iterdir()):
        if p.is_dir():
            idx = p / "index.html"
            if idx.exists():
                out.append({"slug": p.name, "source_index": f"data/generated_sites/{p.name}/index.html"})
    return out
'''
    # Insert helper near other helpers: after get_db if present, else near top
    m = re.search(r"def\s+get_db\s*\(\)\s*:\s*\n(?:.*\n){0,12}", s)
    if m:
        insert_at = m.end()
        s = s[:insert_at] + "\n" + helper + "\n" + s[insert_at:]
    else:
        # after imports
        m2 = re.search(r"^\s*import\s+pathlib\s*$", s, flags=re.M)
        if m2:
            s = s[:m2.end()] + "\n" + helper + "\n" + s[m2.end():]
        else:
            s = helper + "\n" + s

# Patch admin_publish_jobs to compute generated_sites and pass to render_template
# 1) Ensure line exists: generated_sites = _list_generated_sites()
if "generated_sites = _list_generated_sites()" not in s:
    s = re.sub(r"(def\s+admin_publish_jobs\s*\(\)\s*:\s*\n)([\s\S]*?jobs\s*=\s*publish_registry\.list_jobs\([^\n]*\)\n)",
               r"\1\2    generated_sites = _list_generated_sites()\n",
               s, count=1)

# 2) Add generated_sites to render_template call
s = re.sub(r'render_template\(\s*"admin_publish_jobs\.html"\s*,\s*jobs=jobs\s*,\s*status_filter=status_filter\s*\)',
           r'render_template("admin_publish_jobs.html", jobs=jobs, status_filter=status_filter, generated_sites=generated_sites)',
           s, count=1)

APP.write_text(s, encoding="utf-8")
print("OK: Added generated sites dropdown support.")
