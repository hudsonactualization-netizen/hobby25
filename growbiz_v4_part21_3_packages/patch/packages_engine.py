import json, pathlib, datetime

PACKAGES_PATH = pathlib.Path("data") / "packages.json"

def _now():
    return datetime.datetime.utcnow().isoformat() + "Z"

DEFAULT = {
  "updated_at": _now(),
  "packages": [
    {
      "id": "basic",
      "name": "Basic",
      "price": "KES 0 (starter)",
      "tagline": "Fast launch + WhatsApp CTA",
      "includes": [
        "Modern one-page site",
        "WhatsApp call-to-action button",
        "Basic contact + location section",
        "Starter SEO meta tags"
      ],
      "best_for": "New small businesses",
      "active": True
    },
    {
      "id": "standard",
      "name": "Standard",
      "price": "KES 9,999",
      "tagline": "Catalog + gallery + trust",
      "includes": [
        "Everything in Basic",
        "Service / product catalog (prices + Order/Book)",
        "Gallery section",
        "Reviews section",
        "Publish job tracking + client publish status"
      ],
      "best_for": "Businesses selling multiple services",
      "active": True
    },
    {
      "id": "premium",
      "name": "Premium",
      "price": "KES 24,999",
      "tagline": "Lead-gen ready + upgrades",
      "includes": [
        "Everything in Standard",
        "Custom brand styling (theme choice)",
        "Priority workflow + SLA tracking",
        "Domain engine guidance + setup assistance",
        "Monthly update window (change requests)"
      ],
      "best_for": "Businesses scaling & advertising",
      "active": True
    }
  ]
}

def load_packages():
    if not PACKAGES_PATH.exists():
        save_packages(DEFAULT)
        return DEFAULT
    return json.loads(PACKAGES_PATH.read_text(encoding="utf-8"))

def save_packages(doc):
    doc["updated_at"] = _now()
    PACKAGES_PATH.parent.mkdir(parents=True, exist_ok=True)
    PACKAGES_PATH.write_text(json.dumps(doc, indent=2), encoding="utf-8")

def list_active():
    doc = load_packages()
    return [p for p in doc.get("packages", []) if p.get("active", True)]

def get(pkg_id: str):
    doc = load_packages()
    for p in doc.get("packages", []):
        if p.get("id") == pkg_id:
            return p
    return None
