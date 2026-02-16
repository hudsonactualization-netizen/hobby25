# Part 50 apply (idempotent): register accounts blueprint + patch db helpers if needed
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(__file__))  # core_v2/
APP = os.path.join(ROOT, "app_v2.py")
DB = os.path.join(ROOT, "services", "db.py")

# 1) Patch db.py by appending helpers ONLY if missing create_user
dbs = open(DB, "r", encoding="utf-8").read()
if "def create_user(" not in dbs or "pbkdf2_sha256" not in dbs:
    with open(DB, "a", encoding="utf-8") as f:
        f.write("\n\n# ===== Part 50 users helpers (appended) =====\n")
        f.write(open(os.path.join(os.path.dirname(__file__), "..", "services", "_part50_users_helpers.py"), "r", encoding="utf-8").read())
    print("✅ Part50: db.py patched with users helpers")
else:
    print("OK: Part50: db.py already has user helpers")

# 2) Register blueprint in app_v2.py
s = open(APP, "r", encoding="utf-8").read()
if "Part 50: accounts" in s:
    print("OK: Part 50 already installed")
    sys.exit(0)

pattern = r"\n(\s*)return app\s*\n"
m = re.search(pattern, s)
if not m:
    raise SystemExit("ERROR: could not locate return app in core_v2/app_v2.py")
indent = m.group(1)

block = (
    "\n" + indent + "# Part 50: accounts\n"
    + indent + "try:\n"
    + indent + "    from .modules.accounts.routes import bp as accounts_bp\n"
    + indent + "    app.register_blueprint(accounts_bp)\n"
    + indent + "except Exception:\n"
    + indent + "    pass\n\n"
    + indent + "return app\n"
)

s = re.sub(pattern, "\n" + block, s, count=1)
open(APP, "w", encoding="utf-8").write(s)
print("✅ Part50 installed: accounts blueprint")
