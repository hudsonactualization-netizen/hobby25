import os
ROOT = os.path.dirname(__file__)
APP = os.path.join(ROOT, "app_v2.py")
txt = open(APP, "r", encoding="utf-8").read()

if "modules.portal.routes" not in txt:
    insert = """

# Part 66: Unified client portal
try:
    from .modules.portal.routes import bp as portal_bp
    app.register_blueprint(portal_bp)
except Exception:
    pass
"""
    txt = txt.replace("return app", insert + "\n    return app")
    open(APP, "w", encoding="utf-8").write(txt)
    print("Portal blueprint registered.")
else:
    print("Portal already present.")
