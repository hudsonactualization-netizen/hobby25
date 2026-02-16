# Part 51 apply (idempotent): register onboarding blueprint + patch dashboard to show business name
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(__file__))  # core_v2/
APP = os.path.join(ROOT, "app_v2.py")
DASH_ROUTES = os.path.join(ROOT, "modules", "dashboard", "routes.py")

# 1) register blueprint
s = open(APP, "r", encoding="utf-8").read()
if "Part 51: onboarding" not in s:
    pattern = r"\n(\s*)return app\s*\n"
    m = re.search(pattern, s)
    if not m:
        raise SystemExit("ERROR: could not locate return app in core_v2/app_v2.py")
    indent = m.group(1)
    block = (
        "\n" + indent + "# Part 51: onboarding\n"
        + indent + "try:\n"
        + indent + "    from .modules.onboarding.routes import bp as onboarding_bp\n"
        + indent + "    app.register_blueprint(onboarding_bp)\n"
        + indent + "except Exception:\n"
        + indent + "    pass\n\n"
        + indent + "return app\n"
    )
    s = re.sub(pattern, "\n" + block, s, count=1)
    open(APP, "w", encoding="utf-8").write(s)
    print("✅ Part51 installed: onboarding blueprint")
else:
    print("OK: Part51 already installed in app_v2.py")

# 2) patch dashboard route to pass business_name if not already
dr = open(DASH_ROUTES, "r", encoding="utf-8").read()
if "business_profile" not in dr:
    # inject import near top and load profile inside home()
    dr = dr.replace("from flask import Blueprint, render_template, session, redirect",
                    "from flask import Blueprint, render_template, session, redirect\nfrom ...services import business_profile")
    # find home() and add a profile lookup before render_template
    dr = re.sub(r"(def home\(\):\n)([\s\S]*?)(return render_template\(\"dashboard\.html\",)",
                r"\1\2    prof = business_profile.get_profile((session.get('email') or '').strip().lower()) or {}\n\3",
                dr, count=1)
    # add business_name param to render_template if missing
    dr = dr.replace('return render_template("dashboard.html",', 'return render_template("dashboard.html", business_name=prof.get("business_name",""),')
    open(DASH_ROUTES, "w", encoding="utf-8").write(dr)
    print("✅ Part51: dashboard patched to show business name")
else:
    print("OK: dashboard already references business_profile")
