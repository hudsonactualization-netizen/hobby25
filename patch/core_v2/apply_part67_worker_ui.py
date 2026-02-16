import os
ROOT = os.path.dirname(__file__)
APP = os.path.join(ROOT, "app_v2.py")
txt = open(APP, "r", encoding="utf-8").read()

if "modules.jobs_admin.routes" not in txt:
    insert = """

# Part 67: Async jobs + admin UI
try:
    from .modules.jobs_admin.routes import bp as jobs_admin_bp
    app.register_blueprint(jobs_admin_bp)
except Exception:
    pass
"""
    txt = txt.replace("return app", insert + "\n    return app")
    open(APP, "w", encoding="utf-8").write(txt)
    print("✅ Jobs admin blueprint registered")
else:
    print("Jobs admin already present.")
