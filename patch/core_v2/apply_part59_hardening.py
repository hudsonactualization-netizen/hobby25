
import os

ROOT = os.path.dirname(__file__)
APP = os.path.join(ROOT, "app_v2.py")

txt = open(APP, "r", encoding="utf-8").read()

if "modules.hardening.routes" not in txt:
    insert = 