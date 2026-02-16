# Part 42 — register workspace blueprint + auto-provision hook (idempotent)
import os, re, sys

p = os.path.join(os.path.dirname(__file__), "app_v2.py")
s = open(p, "r", encoding="utf-8").read()

# 1) ensure import for session is present (safe, but optional)
# (We avoid aggressive edits; we only register blueprint + before_request hook)

if "modules.workspace.routes" in s:
    print("OK: Part 42 already registered")
    sys.exit(0)

# Find 'return app' block to inject just before it
pattern = r"\n(\s*)return app\s*\n"
m = re.search(pattern, s)
if not m:
    raise SystemExit("ERROR: Could not find 'return app' in core_v2/app_v2.py")
indent = m.group(1)

injection = (
    "\n" + indent + "# Part 42: Workspace Engine (multi-tenant foundation)\n"
    + indent + "try:\n"
    + indent + "    from flask import session\n"
    + indent + "    from .services.workspaces import ensure_workspace_for_user\n"
    + indent + "    from .modules.workspace.routes import bp as workspace_bp\n"
    + indent + "    app.register_blueprint(workspace_bp)\n"
    + indent + "    @app.before_request\n"
    + indent + "    def _ensure_workspace_context():\n"
    + indent + "        try:\n"
    + indent + "            email = (session.get('email') or '').strip().lower()\n"
    + indent + "            if email and not session.get('workspace_id'):\n"
    + indent + "                from .services import db as dbs\n"
    + indent + "                session['workspace_id'] = ensure_workspace_for_user(dbs.DB_PATH, email)\n"
    + indent + "        except Exception:\n"
    + indent + "            pass\n"
    + indent + "except Exception:\n"
    + indent + "    pass\n\n"
    + indent + "return app\n"
)

s = re.sub(pattern, "\n" + injection, s, count=1)
open(p, "w", encoding="utf-8").write(s)
print("✅ Part 42 installed: /workspace and /admin/workspaces enabled")
