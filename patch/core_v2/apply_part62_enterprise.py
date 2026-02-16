import os
ROOT = os.path.dirname(__file__)
APP = os.path.join(ROOT, "app_v2.py")
txt = open(APP, "r", encoding="utf-8").read()

if "modules.enterprise.routes" not in txt:
    insert = """

# Part 62: Enterprise / Compliance
try:
    from .modules.enterprise.routes import bp as enterprise_bp
    app.register_blueprint(enterprise_bp)
except Exception:
    pass
"""
    txt = txt.replace("return app", insert + "\n    return app")
    open(APP, "w", encoding="utf-8").write(txt)
    print("Enterprise blueprint registered.")
else:
    print("Enterprise already present.")
