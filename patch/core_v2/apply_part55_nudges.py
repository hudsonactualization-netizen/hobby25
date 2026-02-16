# Part 55 apply (idempotent)
import os

ROOT = os.path.dirname(__file__)           # core_v2/
APP = os.path.join(ROOT, "app_v2.py")
BASE = os.path.join(ROOT, "templates", "base.html")
BANNER = os.path.join(ROOT, "templates", "_nudge_banner.html")

if not os.path.exists(BANNER):
    raise SystemExit("ERROR: _nudge_banner.html missing. Patch not copied?")

app_txt = open(APP, "r", encoding="utf-8").read()

if "Part 55: nudges" not in app_txt:
    lines = app_txt.splitlines(True)
    out = []
    inserted = False
    for line in lines:
        if (not inserted) and line.strip() == "return app":
            out.append("""# Part 55: nudges
try:
    from .modules.nudges.routes import bp as nudges_bp
    app.register_blueprint(nudges_bp)
except Exception:
    pass

# Part 55: inject nudges into templates
try:
    from .services import nudges as _nudges
    @app.context_processor
    def _inject_nudges():
        try:
            email = (session.get("email") or "").strip().lower()
            if not email:
                return {}
            return {"active_nudges": _nudges.compute_nudges(email)}
        except Exception:
            return {}
except Exception:
    pass

""")
            out.append(line)
            inserted = True
        else:
            out.append(line)
    if not inserted:
        raise SystemExit("ERROR: Could not find 'return app' in app_v2.py")
    open(APP, "w", encoding="utf-8").write("".join(out))
    print("✅ Part55: app_v2.py patched")
else:
    print("OK: Part55 already present in app_v2.py")

base_txt = open(BASE, "r", encoding="utf-8").read()
if "_nudge_banner.html" not in base_txt:
    needle = "{% block content %}"
    if needle in base_txt:
        base_txt = base_txt.replace(needle, needle + "\n{% include '_nudge_banner.html' %}\n", 1)
    else:
        base_txt = "{% include '_nudge_banner.html' %}\n" + base_txt
    open(BASE, "w", encoding="utf-8").write(base_txt)
    print("✅ Part55: base.html includes banner")
else:
    print("OK: base.html already includes banner")
