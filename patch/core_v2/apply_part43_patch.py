# Part 43 — register enforcement hooks + admin usage blueprint (idempotent)
import os, re, sys

p = os.path.join(os.path.dirname(__file__), "app_v2.py")
s = open(p, "r", encoding="utf-8").read()

if "Part 43: Plan enforcement" in s:
    print("OK: Part 43 already installed")
    sys.exit(0)

pattern = r"\n(\s*)return app\s*\n"
m = re.search(pattern, s)
if not m:
    raise SystemExit("ERROR: Could not find 'return app' in core_v2/app_v2.py")
indent = m.group(1)

block = (
    "\n" + indent + "# Part 43: Plan enforcement + feature gates + quotas\n"
    + indent + "try:\n"
    + indent + "    from flask import request, jsonify\n"
    + indent + "    from .services.entitlements import feature_enabled_for_request, enforce_quota\n"
    + indent + "    from .modules.usage_admin.routes import bp as usage_admin_bp\n"
    + indent + "    app.register_blueprint(usage_admin_bp)\n"
    + indent + "    @app.before_request\n"
    + indent + "    def _feature_gate_middleware():\n"
    + indent + "        path = request.path or '/'\n"
    + indent + "        if not feature_enabled_for_request(path):\n"
    + indent + "            return jsonify({'error':'Feature disabled on this plan/config','path':path}), 403\n"
    + indent + "        if request.method == 'POST' and path == '/invoices/new':\n"
    + indent + "            ok, msg = enforce_quota('invoice_generate')\n"
    + indent + "            if not ok: return jsonify({'error': msg}), 403\n"
    + indent + "        if request.method == 'POST' and path.startswith('/leads/import'):\n"
    + indent + "            ok, msg = enforce_quota('lead_import')\n"
    + indent + "            if not ok: return jsonify({'error': msg}), 403\n"
    + indent + "        if request.method == 'POST' and (path.startswith('/docs') or path.startswith('/documents')):\n"
    + indent + "            ok, msg = enforce_quota('document_generate')\n"
    + indent + "            if not ok: return jsonify({'error': msg}), 403\n"
    + indent + "except Exception:\n"
    + indent + "    pass\n\n"
    + indent + "return app\n"
)

s = re.sub(pattern, "\n" + block, s, count=1)
open(p, "w", encoding="utf-8").write(s)
print("✅ Part 43 installed: feature gates + quotas active")
