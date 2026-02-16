import json, os

SETTINGS_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "settings.json")

DEFAULTS = {
    "app_name": "GrowBiz",
    "admin_token": "ADMIN12345",
    "maintenance_window": {
        "enabled": True,
        "start_local": "23:30",
        "end_local": "05:00"
    },
    "payments": {
        "title": "Pay GrowBiz",
        "instructions": "M-Pesa: Send Money to 0700 000 000 (replace).\\nInclude your email in the message if possible.\\nThen submit proof below."
    },
    "pricing": {
        "hide_pricing_until_value": True,
        "plans": [
            {"name":"Free","price":"0","desc":"Starter tools + limited usage"},
            {"name":"Starter","price":"KES 500/mo","desc":"More usage + faster delivery"},
            {"name":"Pro","price":"KES 1500/mo","desc":"All tools + priority"}
        ]
    },
    "entitlements": {
        "starting_credits": {"free": 0, "starter": 30, "pro": 100},
        "plans": {
            "free": {
                "features": {"invoices": True, "booking": True, "leads": True, "referrals": True, "publish_sites": False},
                "limits": {"invoices_per_day": 3, "leads_per_day": 20}
            },
            "starter": {
                "features": {"invoices": True, "booking": True, "leads": True, "referrals": True, "publish_sites": True},
                "limits": {"invoices_per_day": 20, "leads_per_day": 200}
            },
            "pro": {
                "features": {"invoices": True, "booking": True, "leads": True, "referrals": True, "publish_sites": True},
                "limits": {"invoices_per_day": 999, "leads_per_day": 9999}
            }
        }
    }
}

def read_settings():
    path = os.path.abspath(SETTINGS_PATH)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path):
        write_settings(DEFAULTS)
        return DEFAULTS
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return DEFAULTS

def write_settings(d: dict):
    path = os.path.abspath(SETTINGS_PATH)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)

def merge_defaults(s: dict):
    out = dict(DEFAULTS)
    out.update(s or {})
    # nested merges
    out["maintenance_window"] = dict(DEFAULTS["maintenance_window"])
    out["maintenance_window"].update((s or {}).get("maintenance_window", {}) or {})

    out["payments"] = dict(DEFAULTS["payments"])
    out["payments"].update((s or {}).get("payments", {}) or {})

    out["pricing"] = dict(DEFAULTS["pricing"])
    out["pricing"].update((s or {}).get("pricing", {}) or {})

    out["entitlements"] = dict(DEFAULTS["entitlements"])
    out["entitlements"].update((s or {}).get("entitlements", {}) or {})
    out["entitlements"]["starting_credits"] = dict(DEFAULTS["entitlements"]["starting_credits"])
    out["entitlements"]["starting_credits"].update(((s or {}).get("entitlements", {}) or {}).get("starting_credits", {}) or {})

    # merge plans (shallow)
    plans = dict(DEFAULTS["entitlements"]["plans"])
    plans.update((((s or {}).get("entitlements", {}) or {}).get("plans", {}) or {}))
    out["entitlements"]["plans"] = plans
    return out
