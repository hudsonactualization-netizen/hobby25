# Part 49 apply (idempotent): register exports blueprint
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(__file__))  # core_v2/
APP = os.path.join(ROOT, "app_v2.py")

s = open(APP, "r", encoding="utf-8").read()
if "Part 49: exports" in s:
    print("OK: Part 49 already installed")
    sys.exit(0)

pattern = r"\n(\s*)return app\s*\n"
m = re.search(pattern, s)
if not m:
    raise SystemExit("ERROR: could not locate return app in core_v2/app_v2.py")
indent = m.group(1)

block = (
    "\n" + indent + "# Part 49: exports\n"
    + indent + "try:\n"
    + indent + "    from .modules.exports.routes import bp as exports_bp\n"
    + indent + "    app.register_blueprint(exports_bp)\n"
    + indent + "except Exception:\n"
    + indent + "    pass\n\n"
    + indent + "return app\n"
)

s = re.sub(pattern, "\n" + block, s, count=1)
open(APP, "w", encoding="utf-8").write(s)
print("✅ Part49 installed: exports blueprint")
