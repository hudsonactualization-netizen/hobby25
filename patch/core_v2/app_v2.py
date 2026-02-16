# PATCH: Part 29 Auth/Sessions
from flask import Flask, jsonify
from .services.config import load_settings
from .services.settings_io import merge_defaults
from .modules.dashboard.routes import bp as dashboard_bp

def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.secret_key = "dev-secret-change-later"  # change in production
    app.config["SETTINGS"] = merge_defaults(load_settings())

    # Core modules
    app.register_blueprint(dashboard_bp)

    from .modules.invoices.routes import bp as invoices_bp
    app.register_blueprint(invoices_bp)

    from .modules.booking.routes import bp as booking_bp
    app.register_blueprint(booking_bp)

    from .modules.leads.routes import bp as leads_bp
    app.register_blueprint(leads_bp)

    # Referrals (Part 26)
    try:
        from .modules.referral.routes import bp as referral_bp
        app.register_blueprint(referral_bp)
    except Exception:
        pass

    # Payments (Part 27/28)
    try:
        from .modules.payments.routes import bp as payments_bp
        app.register_blueprint(payments_bp)
    except Exception:
        pass

    # Members (Part 28)
    try:
        from .modules.members.routes import bp as members_bp
        app.register_blueprint(members_bp)
    except Exception:
        pass

    # Auth (Part 29)
    from .modules.auth.routes import bp as auth_bp
    app.register_blueprint(auth_bp)

    @app.get("/health")
    def health():
        return {"ok": True}

    @app.get("/__routes")
    def routes_dump():
        out = []
        for r in app.url_map.iter_rules():
            out.append({"rule": str(r), "endpoint": r.endpoint,
                        "methods": sorted([m for m in r.methods if m not in ("HEAD","OPTIONS")])})
        return jsonify(sorted(out, key=lambda x: x["rule"]))

    return app

def main():
    app = create_app()
    app.run(host="0.0.0.0", port=5800)

if __name__ == "__main__":
    main()
