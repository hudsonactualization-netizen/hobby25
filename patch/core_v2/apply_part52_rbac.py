# Part 52 apply (idempotent): register admin_users blueprint + patch db/base
import os, re

ROOT = os.path.dirname(os.path.dirname(__file__))  # core_v2/
APP = os.path.join(ROOT, "app_v2.py")
DB = os.path.join(ROOT, "services", "db.py")
HELPERS = os.path.join(ROOT, "services", "_part52_db_rbac_helpers.py")

# 1) Ensure helpers exist and append to db.py if missing list_users/set_user_role/ensure_users_role_column
dbs = open(DB, "r", encoding="utf-8").read()
needs = ("def list_users(" not in dbs) or ("def set_user_role(" not in dbs) or ("def ensure_users_role_column(" not in dbs)
if needs:
    with open(DB, "a", encoding="utf-8") as f:
        f.write("\n\n" + open(HELPERS, "r", encoding="utf-8").read() + "\n")
    print("✅ Part52: db.py patched")
else:
    print("OK: Part52 db helpers already present")

# 2) Register blueprint in app_v2.py
s = open(APP, "r", encoding="utf-8").read()
if "Part 52: admin users" not in s:
    m = re.search(r"\n(\s*)return app\s*\n", s)
    if not m:
        raise SystemExit("ERROR: could not locate return app")
    indent = m.group(1)
    block = (
        "\n" + indent + "# Part 52: admin users\n"
        + indent + "try:\n"
        + indent + "    from .modules.admin_users.routes import bp as admin_users_bp\n"
        + indent + "    app.register_blueprint(admin_users_bp)\n"
        + indent + "except Exception:\n"
        + indent + "    pass\n\n"
        + indent + "return app\n"
    )
    s = re.sub(r"\n(\s*)return app\s*\n", "\n" + block, s, count=1)
    open(APP, "w", encoding="utf-8").write(s)
    print("✅ Part52: app_v2 registered admin_users")
else:
    print("OK: Part52 already registered")

# 3) Add Admin link (best effort)
BASE = os.path.join(ROOT, "templates", "base.html")
b = open(BASE, "r", encoding="utf-8").read()
if 'href="/admin/users"' not in b:
    b2 = b.replace('href="/logout"', 'href="/admin/users">Admin</a>\n        <a class="btn" href="/logout"')
    if b2 != b:
        open(BASE, "w", encoding="utf-8").write(b2)
        print("✅ Part52: base.html got Admin link")
    else:
        print("OK: base.html unchanged")
else:
    print("OK: Admin link already present")
