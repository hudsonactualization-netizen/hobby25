# Part 39 — inject guardrail import
import os, sys

p = os.path.join(os.path.dirname(__file__), "app_v2.py")
s = open(p, "r", encoding="utf-8").read()

if "limits_guardrails" in s:
    print("Already patched")
    sys.exit(0)

insert = "from .services.limits_guardrails import enforce_limits\n"

s = s.replace("from flask import", insert + "from flask import", 1)

open(p, "w", encoding="utf-8").write(s)
print("Patched app_v2.py for Part 39")
