import os
ROOT = os.path.dirname(__file__)
APP = os.path.join(ROOT, "app_v2.py")
txt = open(APP, "r", encoding="utf-8").read()

if "modules.secrets.routes" not in txt:
    insert = """

# Part 64: Secrets Manager
try:
    from .modules.secrets.routes import bp as secrets_bp
    app.register_blueprint(secrets_bp)
except Exception:
    pass
"""
    txt = txt.replace("return app", insert + "\n    return app")
    open(APP, "w", encoding="utf-8").write(txt)
    print("Secrets blueprint registered.")
else:
    print("Secrets already present.")
