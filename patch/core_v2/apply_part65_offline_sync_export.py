import os
ROOT = os.path.dirname(__file__)
APP = os.path.join(ROOT, "app_v2.py")
txt = open(APP, "r", encoding="utf-8").read()

if "modules.sync_export.routes" not in txt:
    insert = """

# Part 65: Offline + Sync + Export Pack
try:
    from .modules.sync_export.routes import bp as sync_export_bp
    app.register_blueprint(sync_export_bp)
except Exception:
    pass
"""
    txt = txt.replace("return app", insert + "\n    return app")
    open(APP, "w", encoding="utf-8").write(txt)
    print("Sync/Export blueprint registered.")
else:
    print("Sync/Export already present.")
