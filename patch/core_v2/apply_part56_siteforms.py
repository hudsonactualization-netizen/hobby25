# Part 56 apply (idempotent)
import os, re

ROOT = os.path.dirname(__file__)        # core_v2/
APP = os.path.join(ROOT, "app_v2.py")
DASH = os.path.join(ROOT, "modules", "dashboard", "routes.py")

app_txt = open(APP, "r", encoding="utf-8").read()

if "modules.forms.routes" not in app_txt:
    lines = app_txt.splitlines(True)
    out = []
    inserted = False
    for line in lines:
        out.append(line)
        if (not inserted) and ("register_blueprint" in line) and ("leads_bp" in line):
            out.append("\n# Part 56: forms inbox + webhooks\ntry:\n    from .modules.forms.routes import bp as forms_bp\n    app.register_blueprint(forms_bp)\nexcept Exception:\n    pass\n")
            inserted = True

    if not inserted:
        out2 = []
        inserted2 = False
        for line in lines:
            if (not inserted2) and line.strip() == "return app":
                out2.append("# Part 56: forms inbox + webhooks\ntry:\n    from .modules.forms.routes import bp as forms_bp\n    app.register_blueprint(forms_bp)\nexcept Exception:\n    pass\n\n")
                out2.append(line)
                inserted2 = True
            else:
                out2.append(line)
        if not inserted2:
            raise SystemExit("ERROR: Could not patch app_v2.py (no return app found).")
        open(APP, "w", encoding="utf-8").write("".join(out2))
    else:
        open(APP, "w", encoding="utf-8").write("".join(out))
    print("✅ Part56: app_v2.py patched")
else:
    print("OK: Part56 already present in app_v2.py")

if os.path.exists(DASH):
    txt = open(DASH, "r", encoding="utf-8").read()
    if "/admin/forms" not in txt and "cards =" in txt:
        txt = re.sub(r"(cards\s*=\s*\[)", r"\1\n        {\"title\":\"Site Inbox\",\"desc\":\"Messages from client websites\",\"url\":\"/admin/forms\"},", txt, count=1)
        open(DASH, "w", encoding="utf-8").write(txt)
        print("✅ Part56: dashboard tile added")
