import os, sys, re
p = os.path.join(os.path.dirname(__file__), "app_v2.py")
with open(p, "r", encoding="utf-8") as f:
    s = f.read()
if "modules.jobs.routes" in s:
    print("OK: app_v2 already has jobs blueprint")
    sys.exit(0)

# Insert registration near other blueprints (after members/auth block if present)
needle = "from .modules.auth.routes import bp as auth_bp"
if needle in s:
    s = s.replace(needle, needle + "\\n\\n    # Jobs/Worker (Part 31)\\n    try:\\n        from .modules.jobs.routes import bp as jobs_bp\\n        app.register_blueprint(jobs_bp)\\n    except Exception:\\n        pass\\n")
else:
    # fallback: append before return app
    s = re.sub(r"\\n\\s*return app\\n", "\\n\\n    # Jobs/Worker (Part 31)\\n    try:\\n        from .modules.jobs.routes import bp as jobs_bp\\n        app.register_blueprint(jobs_bp)\\n    except Exception:\\n        pass\\n\\n    return app\\n", s, flags=re.M)

with open(p, "w", encoding="utf-8") as f:
    f.write(s)
print("✅ Patched app_v2.py to register jobs blueprint")
