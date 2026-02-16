import json, os, sqlite3, time, datetime
from typing import Optional, Dict, Any, List
from .db import connect

def _now():
    return datetime.datetime.utcnow().isoformat() + "Z"

def ensure_tables():
    con = connect()
    con.execute('''CREATE TABLE IF NOT EXISTS tasks_async(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at_utc TEXT NOT NULL,
        updated_at_utc TEXT NOT NULL,
        kind TEXT NOT NULL,
        heavy INTEGER NOT NULL,
        payload_json TEXT NOT NULL,
        status TEXT NOT NULL,
        attempts INTEGER NOT NULL,
        next_run_at_utc TEXT NOT NULL,
        last_error TEXT
    )''')
    con.commit()
    con.close()

def enqueue_task(kind: str, payload: Dict[str, Any], heavy: bool = True, run_after_sec: int = 0) -> int:
    ensure_tables()
    con = connect()
    now = _now()
    next_run = (datetime.datetime.utcnow() + datetime.timedelta(seconds=int(run_after_sec))).isoformat() + "Z"
    con.execute(
        "INSERT INTO tasks_async(created_at_utc,updated_at_utc,kind,heavy,payload_json,status,attempts,next_run_at_utc,last_error) "
        "VALUES(?,?,?,?,?,?,?,?,?)",
        (now, now, kind, 1 if heavy else 0, json.dumps(payload), "queued", 0, next_run, "")
    )
    con.commit()
    task_id = con.execute("SELECT last_insert_rowid()").fetchone()[0]
    con.close()
    return int(task_id)

def list_tasks(limit: int = 200) -> List[Dict[str, Any]]:
    ensure_tables()
    con = connect()
    rows = con.execute(
        "SELECT id,created_at_utc,updated_at_utc,kind,heavy,status,attempts,next_run_at_utc,last_error,payload_json "
        "FROM tasks_async ORDER BY id DESC LIMIT ?",
        (int(limit),)
    ).fetchall()
    con.close()
    out = []
    for r in rows:
        out.append({
            "id": r[0], "created_at_utc": r[1], "updated_at_utc": r[2],
            "kind": r[3], "heavy": bool(r[4]), "status": r[5],
            "attempts": int(r[6]), "next_run_at_utc": r[7], "last_error": r[8] or "",
            "payload": json.loads(r[9] or "{}")
        })
    return out

def get_due_task() -> Optional[Dict[str, Any]]:
    ensure_tables()
    con = connect()
    now = _now()
    row = con.execute(
        "SELECT id,kind,heavy,payload_json,attempts,next_run_at_utc FROM tasks_async "
        "WHERE status='queued' AND next_run_at_utc <= ? ORDER BY id ASC LIMIT 1",
        (now,)
    ).fetchone()
    con.close()
    if not row:
        return None
    return {"id": row[0], "kind": row[1], "heavy": bool(row[2]), "payload": json.loads(row[3] or "{}"),
            "attempts": int(row[4]), "next_run_at_utc": row[5]}

def mark_running(task_id: int):
    con = connect()
    con.execute("UPDATE tasks_async SET status='running', updated_at_utc=? WHERE id=?", (_now(), int(task_id)))
    con.commit()
    con.close()

def mark_done(task_id: int):
    con = connect()
    con.execute("UPDATE tasks_async SET status='done', updated_at_utc=?, last_error='' WHERE id=?", (_now(), int(task_id)))
    con.commit()
    con.close()

def mark_failed(task_id: int, err: str, backoff_sec: int):
    con = connect()
    attempts = con.execute("SELECT attempts FROM tasks_async WHERE id=?", (int(task_id),)).fetchone()
    attempts = int(attempts[0]) if attempts else 0
    attempts += 1
    next_run = (datetime.datetime.utcnow() + datetime.timedelta(seconds=int(backoff_sec))).isoformat() + "Z"
    con.execute(
        "UPDATE tasks_async SET status='queued', attempts=?, next_run_at_utc=?, last_error=?, updated_at_utc=? WHERE id=?",
        (attempts, next_run, (err or "")[:1000], _now(), int(task_id))
    )
    con.commit()
    con.close()

def cancel(task_id: int):
    con = connect()
    con.execute("UPDATE tasks_async SET status='cancelled', updated_at_utc=? WHERE id=?", (_now(), int(task_id)))
    con.commit()
    con.close()

def requeue(task_id: int):
    con = connect()
    con.execute("UPDATE tasks_async SET status='queued', next_run_at_utc=?, updated_at_utc=?, last_error='' WHERE id=?",
                (_now(), _now(), int(task_id)))
    con.commit()
    con.close()
