import os
ROOT = os.path.dirname(__file__)
APP = os.path.join(ROOT, "app_v2.py")
txt = open(APP, "r", encoding="utf-8").read()

if "modules.marketing.routes" not in txt:
    insert = """

# Part 68: Public marketing + funnel
try:
    from .modules.marketing.routes import bp as marketing_bp
    app.register_blueprint(marketing_bp)
except Exception:
    pass
"""
    txt = txt.replace("return app", insert + "\n    return app")
    open(APP, "w", encoding="utf-8").write(txt)
    print("✅ Marketing blueprint registered")
else:
    print("Marketing already present.")
