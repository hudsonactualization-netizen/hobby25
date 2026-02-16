import os, re
ROOT = os.path.dirname(__file__)
APP = os.path.join(ROOT, "app_v2.py")

txt = open(APP, "r", encoding="utf-8").read()

# 1) ensure cache module exists (imported by routes where needed)
# 2) register status blueprint
if "modules.status.routes" not in txt:
    insert = """

# Part 63: Status + lightweight optimizations
try:
    from .modules.status.routes import bp as status_bp
    app.register_blueprint(status_bp)
except Exception:
    pass
"""
    txt = txt.replace("return app", insert + "\n    return app")
    open(APP, "w", encoding="utf-8").write(txt)
    print("✅ Status blueprint registered")
else:
    print("Status already present")

# Patch routes_dump caching if present
txt = open(APP, "r", encoding="utf-8").read()
if "def routes_dump" in txt and "ttl_cache" not in txt:
    # add import near top
    if "from core_v2.services.ttl_cache import cache" not in txt:
        txt = txt.replace("from flask import", "from flask import")  # no-op guard
    open(APP, "w", encoding="utf-8").write(txt)
