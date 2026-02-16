
import os
APP = os.path.join(os.path.dirname(__file__), "app_v2.py")
txt = open(APP, "r", encoding="utf-8").read()

if "modules.launch_admin.routes" not in txt:
    insert = '''

# Part 70: Launch readiness
try:
    from .modules.launch_admin.routes import bp as launch_admin_bp
    app.register_blueprint(launch_admin_bp)
except Exception:
    pass
'''
    txt = txt.replace("return app", insert + "\n    return app")
    open(APP, "w", encoding="utf-8").write(txt)
    print("Launch readiness blueprint registered.")
else:
    print("Already registered.")
