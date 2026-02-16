# Part 43: __BUILD_ID__
from __future__ import annotations
import sqlite3
from datetime import datetime, timezone

def _connect(db_path: str):
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    return con

def _today_key() -> str:
    return datetime.now(timezone.utc).date().isoformat()

def ensure_usage_tables(db_path: str) -> None:
    con = _connect(db_path)
    try:
        con.execute("""CREATE TABLE IF NOT EXISTS usage_daily (
            workspace_id TEXT NOT NULL,
            day_utc TEXT NOT NULL,
            feature_key TEXT NOT NULL,
            used INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (workspace_id, day_utc, feature_key)
        )""")
        con.commit()
    finally:
        con.close()

def get_usage_today(db_path: str, workspace_id: str, feature_key: str) -> int:
    ensure_usage_tables(db_path)
    con = _connect(db_path)
    try:
        row = con.execute(
            "SELECT used FROM usage_daily WHERE workspace_id=? AND day_utc=? AND feature_key=?",
            (workspace_id, _today_key(), feature_key)
        ).fetchone()
        return int(row["used"]) if row else 0
    finally:
        con.close()

def increment_usage(db_path: str, workspace_id: str, feature_key: str, by: int=1) -> int:
    ensure_usage_tables(db_path)
    con = _connect(db_path)
    try:
        day = _today_key()
        con.execute(
            "INSERT INTO usage_daily (workspace_id, day_utc, feature_key, used) VALUES (?,?,?,?) "
            "ON CONFLICT(workspace_id, day_utc, feature_key) DO UPDATE SET used=used+excluded.used",
            (workspace_id, day, feature_key, int(by))
        )
        con.commit()
        row = con.execute(
            "SELECT used FROM usage_daily WHERE workspace_id=? AND day_utc=? AND feature_key=?",
            (workspace_id, day, feature_key)
        ).fetchone()
        return int(row["used"]) if row else 0
    finally:
        con.close()

def list_today(db_path: str, limit: int=200):
    ensure_usage_tables(db_path)
    con = _connect(db_path)
    try:
        rows = con.execute(
            "SELECT workspace_id, day_utc, feature_key, used FROM usage_daily WHERE day_utc=? ORDER BY used DESC LIMIT ?",
            (_today_key(), int(limit))
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        con.close()
