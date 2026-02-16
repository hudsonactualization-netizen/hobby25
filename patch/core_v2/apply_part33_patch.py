# Part 33 — register docs blueprint (idempotent)
import os, re, sys
p = os.path.join(os.path.dirname(__file__), "app_v2.py")
s = open(p, "r", encoding="utf-8").read()
if "modules.docs.routes" in s:
    print("OK: Part 33 already registered")
    sys.exit(0)
pattern = r"\n(\s*)return app\s*\n"
m = re.search(pattern, s)
if not m:
    raise SystemExit("ERROR: Could not find 'return app' in core_v2/app_v2.py")
indent = m.group(1)
block = (
    "\n" + indent + "# Part 33: Data-to-Document (Docs) + PDF\n"
    + indent + "try:\n"
    + indent + "    from .modules.docs.routes import bp as docs_bp\n"
    + indent + "    app.register_blueprint(docs_bp)\n"
    + indent + "except Exception:\n"
    + indent + "    pass\n\n"
    + indent + "return app\n"
)
s = re.sub(pattern, "\n" + block, s, count=1)
open(p, "w", encoding="utf-8").write(s)
print("✅ Patched app_v2.py to add /docs routes")
