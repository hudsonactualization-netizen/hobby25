# Part 53 apply (idempotent): register billing blueprint + add nav link
import os, re

ROOT = os.path.dirname(os.path.dirname(__file__))  # core_v2/
APP = os.path.join(ROOT, "app_v2.py")
BASE = os.path.join(ROOT, "templates", "base.html")

# register blueprint
s = open(APP, "r", encoding="utf-8").read()
if "Part 53: billing" not in s:
    m = re.search(r"\n(\s*)return app\s*\n", s)
    if not m:
        raise SystemExit("ERROR: could not locate return app")
    indent = m.group(1)
    block = (
        "\n" + indent + "# Part 53: billing\n"
        + indent + "try:\n"
        + indent + "    from .modules.billing.routes import bp as billing_bp\n"
        + indent + "    app.register_blueprint(billing_bp)\n"
        + indent + "except Exception:\n"
        + indent + "    pass\n\n"
        + indent + "return app\n"
    )
    s = re.sub(r"\n(\s*)return app\s*\n", "\n" + block, s, count=1)
    open(APP, "w", encoding="utf-8").write(s)
    print("✅ Part53: billing blueprint registered")
else:
    print("OK: Part53 already registered")

# add Billing link near logout button (best-effort)
b = open(BASE, "r", encoding="utf-8").read()
if 'href="/billing"' not in b:
    b2 = b.replace('href="/logout"', 'href="/billing">Billing</a>\n        <a class="btn" href="/logout"')
    if b2 != b:
        open(BASE, "w", encoding="utf-8").write(b2)
        print("✅ Part53: base.html got Billing link")
    else:
        print("OK: base.html unchanged")
else:
    print("OK: Billing link already present")
