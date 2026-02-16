from core_v2.app_v2 import create_app
app = create_app()
print("Registered GET routes:")
for r in sorted(app.url_map.iter_rules(), key=lambda x: str(x)):
    if "GET" in r.methods:
        print(str(r))
