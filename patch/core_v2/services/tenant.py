# Part 44: PART44-20260213-6f49dc35
from __future__ import annotations
from flask import session, redirect
from typing import Any, Tuple, List, Dict

def current_workspace_id() -> str:
    return (session.get("workspace_id") or "").strip()

def require_workspace(next_path: str = "/workspace"):
    if not current_workspace_id():
        return redirect(next_path)
    return None

def scope_params(where_sql: str, params: Tuple[Any, ...], workspace_id: str) -> Tuple[str, Tuple[Any, ...]]:
    # Append workspace scoping to an existing WHERE clause.
    if not where_sql.strip():
        return "workspace_id=?", (workspace_id,)
    return f"({where_sql}) AND workspace_id=?", params + (workspace_id,)

def only_current(rows: List[Dict[str, Any]], workspace_id: str):
    return [r for r in rows if str(r.get("workspace_id","")) == workspace_id]
