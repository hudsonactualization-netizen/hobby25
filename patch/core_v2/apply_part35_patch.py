# Part 35 — register API + webhooks + admin api keys (idempotent)
import os, re, sys
p = os.path.join(os.path.dirname(__file__), "app_v2.py")
s = open(p, "r", encoding="utf-8").read()
if "services.api_keys" in s and "modules.api.routes" in s:
    print("OK: Part 35 already registered")
    sys.exit(0)

pattern = r"\n(\s*)return app\s*\n"
m = re.search(pattern, s)
if not m:
    raise SystemExit("ERROR: Could not find 'return app' in core_v2/app_v2.py")
indent = m.group(1)

block = (
    "\n" + indent + "# Part 35: API + Webhooks\n"
    + indent + "try:\n"
    + indent + "    from .modules.api.routes import bp_api, bp_webhooks, bp_admin\n"
    + indent + "    app.register_blueprint(bp_api)\n"
    + indent + "    app.register_blueprint(bp_webhooks)\n"
    + indent + "    app.register_blueprint(bp_admin)\n"
    + indent + "except Exception:\n"
    + indent + "    pass\n\n"
    + indent + "return app\n"
)
s = re.sub(pattern, "\n" + block, s, count=1)
open(p, "w", encoding="utf-8").write(s)
print("✅ Patched app_v2.py to add /api/v1 + /webhooks + /admin/api-keys")
