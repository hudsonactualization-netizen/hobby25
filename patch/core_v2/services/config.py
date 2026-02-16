import json, os

DEFAULTS = {
  "app_name": "GrowBiz Online",
  "currency": "KES",
  "public_base_url": "",
  "business_defaults": {
    "business_name": "Your Business",
    "phone_whatsapp": ""
  },
  "billing": {
    "free_watermark_enabled": True
  },
  "free_limits": {
    "catalog_items": 10,
    "websites": 1,
    "publish_per_day": 3
  },
  "ui": {
    "primary_action_label": "Create Invoice / Quote"
  }
}

def config_path() -> str:
    return os.path.join(os.path.dirname(__file__), "..", "data", "settings.json")

def _deep_merge(a: dict, b: dict) -> dict:
    out = dict(a or {})
    for k, v in (b or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out

def load_settings() -> dict:
    path = os.path.abspath(config_path())
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            json.dump(DEFAULTS, f, indent=2)
        return DEFAULTS
    try:
        with open(path, "r") as f:
            data = json.load(f)
        return _deep_merge(DEFAULTS, data or {})
    except Exception:
        return DEFAULTS
