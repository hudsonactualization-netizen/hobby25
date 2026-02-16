import re, sys, pathlib

APP = pathlib.Path(__file__).resolve().parent / "app.py"
if not APP.exists():
    # allow running from project root where app.py is present
    alt = pathlib.Path.cwd() / "app.py"
    if alt.exists():
        APP = alt
    else:
        print("ERROR: app.py not found. Run from the folder that contains app.py (~/growbiz_v3_stitched_demo/app).")
        sys.exit(1)

s = APP.read_text(encoding="utf-8")

# Guard: if routes already exist, do nothing
if "/domain/start" in s or "def domain_start" in s:
    print("OK: Domain routes already present in app.py (no changes).")
    sys.exit(0)

# Ensure render_template is imported
if re.search(r"from\s+flask\s+import\s+.*render_template", s) is None:
    s = re.sub(r"from\s+flask\s+import\s+([^\n]+)",
               lambda m: m.group(0) + ", render_template" if "render_template" not in m.group(1) else m.group(0),
               s, count=1)

# Ensure domain_engine import exists
if "import domain_engine" not in s and "from domain_engine" not in s:
    # insert after other local imports or near top
    # try after Flask import block
    s = re.sub(r"(from\s+flask\s+import[^\n]+\n)", r"\1import domain_engine\n", s, count=1)

ROUTES = r'''
# ---------------- Part 18: Domain & Hosting Engine v1 ----------------
@app.route("/domain/start")
def domain_start():
    return render_template("domain_start.html")

@app.route("/domain/dns")
def domain_dns():
    token = domain_engine.generate_verification_token()
    recs = domain_engine.expected_dns_records(token)
    lines = []
    for r in recs:
        lines.append(f'{r["type"]}\t{r["name"]}\t{r["value"]}')
    records = "\n".join(lines)
    return render_template("domain_dns.html", records=records)

@app.route("/domain/status")
def domain_status():
    # v1 scaffold: always shows pending_dns until cloud verifier is added
    return render_template("domain_status.html", status="pending_dns (v1 scaffold)")
# ---------------- End Part 18 ----------------
'''

# Insert routes near the end of file, but before if __name__ == "__main__" if present
m = re.search(r'\nif\s+__name__\s*==\s*[\'"]__main__[\'"]\s*:\s*\n', s)
if m:
    insert_at = m.start()
    s = s[:insert_at] + "\n" + ROUTES + "\n" + s[insert_at:]
else:
    s = s.rstrip() + "\n\n" + ROUTES + "\n"

APP.write_text(s, encoding="utf-8")
print("OK: Added Part 18 domain routes to app.py")
