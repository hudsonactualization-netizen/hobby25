import json, pathlib, datetime, uuid

REQ_PATH = pathlib.Path("data") / "package_requests.json"

def _now():
    return datetime.datetime.utcnow().isoformat() + "Z"

def load_all():
    if not REQ_PATH.exists():
        return {"updated_at": _now(), "requests": []}
    return json.loads(REQ_PATH.read_text(encoding="utf-8"))

def add_request(req: dict):
    doc = load_all()
    req = dict(req)
    req.setdefault("id", str(uuid.uuid4())[:8])
    req.setdefault("created_at_utc", _now())
    doc["requests"].append(req)
    doc["updated_at"] = _now()
    REQ_PATH.parent.mkdir(parents=True, exist_ok=True)
    REQ_PATH.write_text(json.dumps(doc, indent=2), encoding="utf-8")
    return req

def list_requests(limit=200):
    doc = load_all()
    items = list(reversed(doc.get("requests", [])))
    return items[:limit]
