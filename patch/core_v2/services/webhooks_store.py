from __future__ import annotations
# Part 35 fresh build: PART35-20260213-767cb476
import sqlite3, time, uuid, json
from typing import Any, Dict, List, Optional

def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

def _ensure(con: sqlite3.Connection):
    con.execute("""CREATE TABLE IF NOT EXISTS inbound_webhooks (
        webhook_id TEXT PRIMARY KEY,
        created_at_utc TEXT NOT NULL,
        source TEXT,
        event_type TEXT,
        headers_json TEXT NOT NULL,
        body_json TEXT NOT NULL
    )""")
    con.execute("CREATE INDEX IF NOT EXISTS idx_webhooks_time ON inbound_webhooks(created_at_utc)")
    con.commit()

def store_webhook(db_path: str, source: str, event_type: str, headers: Dict[str, Any], body: Any) -> str:
    con = sqlite3.connect(db_path)
    try:
        _ensure(con)
        wid = uuid.uuid4().hex[:12]
        con.execute(
            "INSERT INTO inbound_webhooks (webhook_id, created_at_utc, source, event_type, headers_json, body_json) VALUES (?,?,?,?,?,?)",
            (wid, _now(), (source or ""), (event_type or ""), json.dumps(headers or {}, ensure_ascii=False), json.dumps(body, ensure_ascii=False))
        )
        con.commit()
        return wid
    finally:
        con.close()
