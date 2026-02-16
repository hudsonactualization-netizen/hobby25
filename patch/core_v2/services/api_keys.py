from __future__ import annotations
# Part 35 fresh build: PART35-20260213-767cb476
import sqlite3, time, uuid, hashlib
from typing import Any, Dict, List, Optional

def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

def _ensure(con: sqlite3.Connection):
    con.execute("""CREATE TABLE IF NOT EXISTS api_keys (
        key_id TEXT PRIMARY KEY,
        created_at_utc TEXT NOT NULL,
        created_by TEXT NOT NULL,
        label TEXT NOT NULL,
        key_hash TEXT NOT NULL,
        revoked INTEGER NOT NULL DEFAULT 0,
        revoked_at_utc TEXT
    )""")
    con.execute("CREATE INDEX IF NOT EXISTS idx_api_keys_hash ON api_keys(key_hash)")
    con.execute("CREATE INDEX IF NOT EXISTS idx_api_keys_revoked ON api_keys(revoked)")
    con.commit()

def _hash_key(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def create_key(db_path: str, created_by: str, label: str) -> Dict[str, str]:
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    try:
        _ensure(con)
        key_id = uuid.uuid4().hex[:10]
        raw = "gb_" + uuid.uuid4().hex + uuid.uuid4().hex[:8]
        h = _hash_key(raw)
        con.execute(
            "INSERT INTO api_keys (key_id, created_at_utc, created_by, label, key_hash, revoked, revoked_at_utc) VALUES (?,?,?,?,?,?,?)",
            (key_id, _now(), (created_by or "admin").lower(), (label or "API Key").strip(), h, 0, None)
        )
        con.commit()
        return {"key_id": key_id, "api_key": raw}
    finally:
        con.close()

def list_keys(db_path: str, limit: int=50) -> List[Dict[str, Any]]:
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    try:
        _ensure(con)
        rows = con.execute("SELECT key_id, created_at_utc, created_by, label, revoked, revoked_at_utc FROM api_keys ORDER BY created_at_utc DESC LIMIT ?", (int(limit),)).fetchall()
        return [dict(r) for r in rows]
    finally:
        con.close()

def revoke_key(db_path: str, key_id: str) -> bool:
    con = sqlite3.connect(db_path)
    try:
        _ensure(con)
        con.execute("UPDATE api_keys SET revoked=1, revoked_at_utc=? WHERE key_id=?", (_now(), key_id))
        con.commit()
        return con.total_changes > 0
    finally:
        con.close()

def verify_key(db_path: str, raw_key: str) -> bool:
    if not raw_key or not str(raw_key).strip():
        return False
    con = sqlite3.connect(db_path)
    try:
        _ensure(con)
        h = _hash_key(str(raw_key).strip())
        row = con.execute("SELECT revoked FROM api_keys WHERE key_hash=?", (h,)).fetchone()
        if not row:
            return False
        return int(row[0] or 0) == 0
    finally:
        con.close()
