import re, sys, pathlib

APP = pathlib.Path.cwd() / "app.py"
if not APP.exists():
    print("ERROR: app.py not found. Run from ~/growbiz_v3_stitched_demo/app")
    sys.exit(1)

s = APP.read_text(encoding="utf-8")

if "def admin_theme_preview" not in s:
    print("ERROR: /admin/theme/preview route not found in app.py. Install ThemePack v1 first.")
    sys.exit(1)

# Ensure json import exists somewhere
if re.search(r"^\s*import\s+json\s*$", s, flags=re.M) is None:
    # insert after other imports near top
    m = re.search(r"^(from\s+flask\s+import[^\n]+\n)", s, flags=re.M)
    if m:
        insert_at = m.end()
        s = s[:insert_at] + "import json\n" + s[insert_at:]
    else:
        s = "import json\n" + s

# Ensure request imported from flask
m = re.search(r"^from\s+flask\s+import\s+([^\n]+)$", s, flags=re.M)
if m:
    imp = m.group(1)
    if "request" not in imp:
        # add request
        new_imp = imp.strip() + ", request"
        s = s[:m.start(1)] + new_imp + s[m.end(1):]
else:
    # no flask import line found, do nothing
    pass

APP.write_text(s, encoding="utf-8")
print("OK: Added missing imports (json/request) for theme preview.")
