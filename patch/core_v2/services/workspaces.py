# Part 42: PART42-20260213-6f981303
from __future__ import annotations
import sqlite3
from typing import Optional, Dict, Any, List

def _connect(db_path: str):
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    return con

def ensure_workspace_tables(db_path: str) -> None:
    con = _connect(db_path)
    try:
        con.execute("""CREATE TABLE IF NOT EXISTS workspaces (
            id TEXT PRIMARY KEY,
            created_at_utc TEXT NOT NULL,
            name TEXT NOT NULL
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS user_workspaces (
            user_email TEXT NOT NULL,
            workspace_id TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'owner',
            PRIMARY KEY (user_email, workspace_id)
        )""")
        con.commit()
    finally:
        con.close()

def get_user_workspace_id(db_path: str, user_email: str) -> Optional[str]:
    ensure_workspace_tables(db_path)
    con = _connect(db_path)
    try:
        row = con.execute(
            "SELECT workspace_id FROM user_workspaces WHERE user_email=? ORDER BY rowid DESC LIMIT 1",
            (user_email.lower().strip(),)
        ).fetchone()
        return row["workspace_id"] if row else None
    finally:
        con.close()

def ensure_workspace_for_user(db_path: str, user_email: str) -> str:
    """Idempotent: returns existing workspace_id or creates one."""
    user_email = user_email.lower().strip()
    wid = get_user_workspace_id(db_path, user_email)
    if wid:
        return wid

    # create workspace
    import uuid
    from datetime import datetime, timezone
    wid = "ws_" + uuid.uuid4().hex[:12]
    now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    name = user_email.split("@")[0].replace(".", " ").strip().title() or "My Workspace"

    con = _connect(db_path)
    try:
        ensure_workspace_tables(db_path)
        con.execute("INSERT INTO workspaces (id, created_at_utc, name) VALUES (?,?,?)", (wid, now, name))
        con.execute("INSERT INTO user_workspaces (user_email, workspace_id, role) VALUES (?,?,?)", (user_email, wid, "owner"))
        con.commit()
        return wid
    finally:
        con.close()

def list_workspaces(db_path: str) -> List[Dict[str, Any]]:
    ensure_workspace_tables(db_path)
    con = _connect(db_path)
    try:
        rows = con.execute(
            "SELECT w.id, w.created_at_utc, w.name, COUNT(uw.user_email) AS users "
            "FROM workspaces w LEFT JOIN user_workspaces uw ON uw.workspace_id=w.id "
            "GROUP BY w.id ORDER BY w.created_at_utc DESC"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        con.close()
