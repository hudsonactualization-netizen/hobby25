import requests, sys
base="http://127.0.0.1:5800"
routes=requests.get(base+"/__routes", timeout=3).json()
rules=[r["rule"] for r in routes]
need=["/pay","/pay/submit","/admin/payments","/admin/settings/pricing"]
missing=[n for n in need if n not in rules]
print("MISSING" if missing else "OK", missing)
sys.exit(0 if not missing else 1)
