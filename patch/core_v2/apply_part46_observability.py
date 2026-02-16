# Part 46 — Observability patch (idempotent)
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(__file__))  # core_v2/
APP = os.path.join(ROOT, "app_v2.py")

s = open(APP, "r", encoding="utf-8").read()
if "Part 46: observability" in s:
    print("OK: Part 46 already installed")
    sys.exit(0)

# Ensure imports for logging + uuid + time
if "import logging" not in s:
    s = s.replace("import os", "import os\nimport logging\nimport uuid\nimport time\n")

# Configure logging after app creation
s = re.sub(
    r"(app\s*=\s*Flask\([^\n]+\)\n)",
    r"\1\n    # Part 46: observability\n    LOG_PATH = os.path.join(os.path.expanduser('~'), 'growbiz_corev2.log')\n"
    r"    logging.basicConfig(\n"
    r"        level=logging.INFO,\n"
    r"        format='%(asctime)s %(levelname)s %(message)s',\n"
    r"        handlers=[logging.FileHandler(LOG_PATH), logging.StreamHandler()]\n"
    r"    )\n",
    s,
    count=1
)

# Insert blueprint + middleware + error handlers before return app
pattern = r"\n(\s*)return app\s*\n"
m = re.search(pattern, s)
if not m:
    raise SystemExit("ERROR: could not locate return app in core_v2/app_v2.py")
indent = m.group(1)

block = (
    "\n" + indent + "# Part 46: observability middleware + blueprint\n"
    + indent + "try:\n"
    + indent + "    from flask import g\n"
    + indent + "    from .modules.observability.routes import bp as observability_bp\n"
    + indent + "    app.register_blueprint(observability_bp)\n"
    + indent + "    @app.before_request\n"
    + indent + "    def _obs_before():\n"
    + indent + "        g._t0 = time.time()\n"
    + indent + "        g.request_id = uuid.uuid4().hex[:12]\n"
    + indent + "    @app.after_request\n"
    + indent + "    def _obs_after(resp):\n"
    + indent + "        try:\n"
    + indent + "            ms = int((time.time() - getattr(g, '_t0', time.time())) * 1000)\n"
    + indent + "            rid = getattr(g, 'request_id', '-')\n"
    + indent + "            logging.info(f\"rid={rid} {resp.status_code} {ms}ms {request.method} {request.path}\")\n"
    + indent + "        except Exception:\n"
    + indent + "            pass\n"
    + indent + "        return resp\n"
    + indent + "    @app.errorhandler(404)\n"
    + indent + "    def _err404(e):\n"
    + indent + "        return render_template('error_404.html'), 404\n"
    + indent + "    @app.errorhandler(500)\n"
    + indent + "    def _err500(e):\n"
    + indent + "        return render_template('error_500.html'), 500\n"
    + indent + "except Exception:\n"
    + indent + "    pass\n\n"
    + indent + "return app\n"
)

s = re.sub(pattern, "\n" + block, s, count=1)
open(APP, "w", encoding="utf-8").write(s)
print("✅ Part 46 installed: logging + healthz/status + admin logs")
