# Part 30 — register appdash blueprint (idempotent)
import os, re, sys

p = os.path.join(os.path.dirname(__file__), "app_v2.py")
s = open(p, "r", encoding="utf-8").read()

if "modules.appdash.routes" in s:
    print("OK: Part 30 already registered")
    sys.exit(0)

pattern = r"\n(\s*)return app\s*\n"
m = re.search(pattern, s)
if not m:
    raise SystemExit("ERROR: Could not find 'return app' in core_v2/app_v2.py")

indent = m.group(1)
block = (
    f"\n{indent}# Part 30: User Dashboard + Upgrade\n"
    f"{indent}try:\n"
    f"{indent}    from .modules.appdash.routes import bp as appdash_bp\n"
    f"{indent}    app.register_blueprint(appdash_bp)\n"
    f"{indent}except Exception:\n"
    f"{indent}    pass\n\n"
    f"{indent}return app\n"
)

s = re.sub(pattern, "\n" + block, s, count=1)
open(p, "w", encoding="utf-8").write(s)
print("✅ Patched app_v2.py to add /app and /upgrade")
