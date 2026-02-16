import sys, json, urllib.request
base="http://127.0.0.1:5800"
try:
    with urllib.request.urlopen(base + "/__routes", timeout=3) as r:
        routes = json.loads(r.read().decode("utf-8"))
except Exception as e:
    print("FAIL:", e)
    sys.exit(1)
rules = [x.get("rule") for x in routes]
need = ["/app","/upgrade"]
missing = [n for n in need if n not in rules]
print("OK" if not missing else "MISSING", missing)
sys.exit(0 if not missing else 2)
