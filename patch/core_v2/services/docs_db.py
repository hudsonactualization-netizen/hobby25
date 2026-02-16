from __future__ import annotations
# Part 33 fresh build: PART33-20260213-1c0478ac
import sqlite3, json, time, uuid
from typing import Any, Dict, List, Optional

def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

def _ensure_docs(con: sqlite3.Connection):
    con.execute("""CREATE TABLE IF NOT EXISTS documents (
        doc_id TEXT PRIMARY KEY,
        created_at_utc TEXT NOT NULL,
        updated_at_utc TEXT NOT NULL,
        created_by TEXT NOT NULL,
        doc_type TEXT NOT NULL,
        title TEXT NOT NULL,
        client_name TEXT,
        fields_json TEXT NOT NULL,
        body_text TEXT NOT NULL
    )""")
    con.commit()

def create_document(db_path: str, created_by: str, doc_type: str, title: str, client_name: str, fields: Dict[str, Any], body_text: str) -> Dict[str, Any]:
    doc_id = uuid.uuid4().hex[:10]
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    try:
        _ensure_docs(con)
        now = _now()
        con.execute(
            "INSERT INTO documents (doc_id, created_at_utc, updated_at_utc, created_by, doc_type, title, client_name, fields_json, body_text) VALUES (?,?,?,?,?,?,?,?,?)",
            (doc_id, now, now, (created_by or "system"), (doc_type or "doc"), (title or "Document"), (client_name or ""), json.dumps(fields or {}, ensure_ascii=False), (body_text or ""))
        )
        con.commit()
        row = con.execute("SELECT * FROM documents WHERE doc_id=?", (doc_id,)).fetchone()
        return dict(row)
    finally:
        con.close()

def get_document(db_path: str, doc_id: str) -> Optional[Dict[str, Any]]:
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    try:
        _ensure_docs(con)
        row = con.execute("SELECT * FROM documents WHERE doc_id=?", (doc_id,)).fetchone()
        return dict(row) if row else None
    finally:
        con.close()

def list_documents(db_path: str, limit: int=50, created_by: Optional[str]=None) -> List[Dict[str, Any]]:
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    try:
        _ensure_docs(con)
        if created_by:
            rows = con.execute("SELECT * FROM documents WHERE created_by=? ORDER BY created_at_utc DESC LIMIT ?", (created_by, int(limit))).fetchall()
        else:
            rows = con.execute("SELECT * FROM documents ORDER BY created_at_utc DESC LIMIT ?", (int(limit),)).fetchall()
        return [dict(r) for r in rows]
    finally:
        con.close()
