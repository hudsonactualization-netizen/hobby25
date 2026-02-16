import requests, sys
base="http://127.0.0.1:5800"
routes=requests.get(base+"/__routes", timeout=3).json()
rules=[r["rule"] for r in routes]
need=["/referrals","/ref/<code>","/admin/referrals"]
ok = ("/referrals" in rules) and any(r.startswith("/ref/") for r in rules) and ("/admin/referrals" in rules)
print("OK" if ok else "MISSING", [r for r in rules if r.startswith("/ref") or r.startswith("/admin/ref")])
sys.exit(0 if ok else 1)
