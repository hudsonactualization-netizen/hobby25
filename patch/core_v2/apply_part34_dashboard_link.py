# Part 34 — add Analytics button to dashboard (best-effort)
import os, re
p = os.path.join(os.path.dirname(__file__), "templates", "dashboard.html")
if not os.path.exists(p):
    print("SKIP: dashboard.html not found")
    raise SystemExit(0)
s = open(p, "r", encoding="utf-8").read()
if "/analytics" in s:
    print("OK: Analytics link already present")
    raise SystemExit(0)

# insert into hero-actions if present
if "hero-actions" in s:
    s = re.sub(r'(<div class="hero-actions">)', r'\\1\\n    <a class="btn" href="/analytics">Analytics</a>', s, count=1)
else:
    s += "\\n<a class=\\"btn\\" href=\\"/analytics\\">Analytics</a>\\n"
open(p, "w", encoding="utf-8").write(s)
print("✅ Added Analytics button to dashboard.html")
