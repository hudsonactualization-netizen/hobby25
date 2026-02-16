import re, sys, pathlib

APP = pathlib.Path.cwd() / "app.py"
if not APP.exists():
    print("ERROR: app.py not found. Run from ~/growbiz_v3_stitched_demo/app")
    sys.exit(1)

s = APP.read_text(encoding="utf-8")

# Ensure import fulfillment_engine exists
if "import fulfillment_engine" not in s:
    if "import package_requests" in s:
        s = s.replace("import package_requests", "import package_requests\nimport fulfillment_engine", 1)
    else:
        s = re.sub(r"(from\s+flask\s+import[^\n]+\n)", r"\1import fulfillment_engine\n", s, count=1)

# Locate request_package function by its route
m = re.search(r"@app\.route\(\"/request/package/<pkg_id>\"[^\n]*\)\s*\ndef\s+[a-zA-Z0-9_]+\(\s*pkg_id\s*\)\s*:", s)
if not m:
    print("ERROR: Could not find /request/package/<pkg_id> route in app.py")
    sys.exit(1)

fn_start = m.start()

# Find end of that function by next decorator or __main__
m_end = re.search(r"\n@app\.route\(|\nif\s+__name__\s*==\s*[\'\"]__main__[\'\"]\s*:", s[m.end():])
fn_end = (m.end() + m_end.start()) if m_end else len(s)

fn = s[fn_start:fn_end]

ret_pat = r'return\s+render_template\("request_submitted\.html",\s*req=req\)'
m_ret = re.search(ret_pat, fn)
if not m_ret:
    print("ERROR: Could not find return render_template('request_submitted.html', req=req) inside request_package.")
    sys.exit(1)

ret_line_start = fn.rfind("\n", 0, m_ret.start()) + 1
indent = re.match(r"[ \t]*", fn[ret_line_start:]).group(0)

anchor_pat = r"(req\s*=\s*package_requests\.add_request\(\{[\s\S]*?\}\)\s*)"
m_anchor = re.search(anchor_pat, fn)
if not m_anchor:
    print("ERROR: Could not find req = package_requests.add_request({...}) in request_package POST block.")
    sys.exit(1)

anchor_end = m_anchor.end(1)
between = fn[anchor_end:ret_line_start]

# Wipe any prior broken/duplicate auto blocks in that region
if re.search(r"fulfill_package_request|Auto Fulfillment|auto_slug|auto_job_id|auto_error", between):
    between_clean = "\n"
else:
    between_clean = between

block = f"""{indent}# =========================
{indent}# Part 21.5 Auto Fulfillment
{indent}# =========================
{indent}try:
{indent}    auto = fulfillment_engine.fulfill_package_request(
{indent}        package_id=pkg_id,
{indent}        business_name=req.get(\"business_name\", \"\"),
{indent}        whatsapp=req.get(\"whatsapp\", \"\"),
{indent}        notes=req.get(\"notes\", \"\"),
{indent}        db_path=\"data/control_panel.db\",
{indent}        actor=\"system\"
{indent}    )
{indent}    req[\"auto_slug\"] = auto.get(\"slug\")
{indent}    req[\"auto_job_id\"] = auto.get(\"job_id\")
{indent}except Exception as e:
{indent}    req[\"auto_error\"] = str(e)
"""

fn_fixed = fn[:anchor_end] + between_clean + block + fn[ret_line_start:]
s_fixed = s[:fn_start] + fn_fixed + s[fn_end:]

APP.write_text(s_fixed, encoding="utf-8")
print("OK: Repaired Part 21.5 auto-fulfillment block and ensured import fulfillment_engine.")
