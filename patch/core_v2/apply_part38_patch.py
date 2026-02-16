# Part 38 — register system blueprint (idempotent)
import os, sys

app_v2 = os.path.join(os.path.dirname(__file__), "app_v2.py")
s = open(app_v2, "r", encoding="utf-8").read()

if "modules.system.routes" in s:
    print("OK: Part 38 already registered")
    sys.exit(0)

marker = "return app"
if marker not in s:
    raise SystemExit("ERROR: Could not find 'return app' in core_v2/app_v2.py")

insert = '''
    # Part 38: System admin (backup/export/restore)
    try:
        from .modules.system.routes import bp as system_bp
        app.register_blueprint(system_bp)
    except Exception:
        pass

'''
s = s.replace(marker, insert + "    " + marker)
open(app_v2, "w", encoding="utf-8").write(s)
print("✅ Patched app_v2.py to register /admin/system routes")
