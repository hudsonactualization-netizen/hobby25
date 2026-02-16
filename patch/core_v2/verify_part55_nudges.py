# Verify Part 55
import pathlib
root = pathlib.Path(__file__).resolve().parents[0]
app = (root / "app_v2.py").read_text(encoding="utf-8")
print("nudges blueprint import:", "modules.nudges.routes" in app)
print("injector present:", "_inject_nudges" in app)
base = (root / "templates" / "base.html").read_text(encoding="utf-8")
print("banner included:", "_nudge_banner.html" in base)
