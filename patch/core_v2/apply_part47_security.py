# Part 47 apply script (idempotent): register middleware + admin blueprint
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(__file__))  # core_v2/
APP = os.path.join(ROOT, "app_v2.py")

s = open(APP, "r", encoding="utf-8").read()
if "Part 47: security middleware" in s:
    print("OK: Part 47 already installed")
    sys.exit(0)

pattern = r"\n(\s*)return app\s*\n"
m = re.search(pattern, s)
if not m:
    raise SystemExit("ERROR: could not locate return app in core_v2/app_v2.py")
indent = m.group(1)

block = (
    "\n" + indent + "# Part 47: security middleware\n"
    + indent + "try:\n"
    + indent + "    from .services import security as sec\n"
    + indent + "    from .modules.security.routes import bp as security_admin_bp\n"
    + indent + "    app.register_blueprint(security_admin_bp)\n"
    + indent + "    sec.ensure_tables()\n"
    + indent + "    @app.before_request\n"
    + indent + "    def _sec_guard():\n"
    + indent + "        ip = (request.headers.get('CF-Connecting-IP') or request.headers.get('X-Forwarded-For') or request.remote_addr or '').split(',')[0].strip()\n"
    + indent + "        ok, msg = sec.check_rate_limit(ip, request.path)\n"
    + indent + "        if not ok:\n"
    + indent + "            return ('Too Many Requests', 429)\n"
    + indent + "except Exception:\n"
    + indent + "    pass\n\n"
    + indent + "return app\n"
)

s = re.sub(pattern, "\n" + block, s, count=1)
open(APP, "w", encoding="utf-8").write(s)
print("✅ Part47 installed: rate limiting + security admin dashboard")
