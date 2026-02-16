import json, pathlib, uuid, datetime

CATALOG_PATH = pathlib.Path("data") / "catalog.json"

def _now():
    return datetime.datetime.utcnow().isoformat() + "Z"

def load_catalog():
    if not CATALOG_PATH.exists():
        return {"items": [], "updated_at": _now()}
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))

def save_catalog(cat):
    cat["updated_at"] = _now()
    CATALOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CATALOG_PATH.write_text(json.dumps(cat, indent=2), encoding="utf-8")

def add_item(item):
    cat = load_catalog()
    item.setdefault("id", str(uuid.uuid4())[:8])
    item.setdefault("active", True)
    cat["items"].append(item)
    save_catalog(cat)
    return item

def list_active():
    return [i for i in load_catalog().get("items", []) if i.get("active")]
