# Part 36 — add Automation link to dashboard (best-effort)
import os, re
p = os.path.join(os.path.dirname(__file__), "templates", "dashboard.html")
if not os.path.exists(p):
    print("SKIP: dashboard.html not found")
    raise SystemExit(0)
s = open(p, "r", encoding="utf-8").read()
if "/admin/automation" in s:
    print("OK: Automation link already present")
    raise SystemExit(0)
if "hero-actions" in s:
    s = re.sub(r'(<div class="hero-actions">)', r'\1\n    <a class="btn" href="/admin/automation">Automation</a>', s, count=1)
else:
    s += "\n<a class=\"btn\" href=\"/admin/automation\">Automation</a>\n"
open(p, "w", encoding="utf-8").write(s)
print("✅ Added Automation button to dashboard.html")
