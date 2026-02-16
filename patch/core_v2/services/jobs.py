import os, json, sqlite3, datetime
from typing import Optional, Dict, Any, List

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "settings.db"))

def _now() -> str:
    return datetime.datetime.utcnow().isoformat() + "Z"

def _con():
    con = sqlite3.connect(DB_PATH, timeout=10)
    try:
        con.execute("PRAGMA journal_mode=WAL")
        con.execute("PRAGMA synchronous=NORMAL")
    except Exception:
        pass
    return con

def ensure_tables():
    con = _con()
    con.execute(
        "CREATE TABLE IF NOT EXISTS jobs("
        "id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "created_at_utc TEXT NOT NULL,"
        "updated_at_utc TEXT NOT NULL,"
        "created_by TEXT NOT NULL,"
        "kind TEXT NOT NULL,"
        "payload_json TEXT NOT NULL,"
        "status TEXT NOT NULL,"
        "attempts INTEGER NOT NULL,"
        "max_attempts INTEGER NOT NULL,"
        "next_run_utc TEXT NOT NULL,"
        "last_error TEXT)"
    )
    con.execute(
        "CREATE TABLE IF NOT EXISTS job_events("
        "id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "ts_utc TEXT NOT NULL,"
        "job_id INTEGER NOT NULL,"
        "event TEXT NOT NULL,"
        "detail TEXT NOT NULL)"
    )
    con.commit()
    con.close()

def log_event(job_id:int, event:str, detail:str=""):
    con = _con()
    con.execute(
        "INSERT INTO job_events(ts_utc,job_id,event,detail) VALUES(?,?,?,?)",
        (_now(), int(job_id), event, detail or "")
    )
    con.commit()
    con.close()

def enqueue(kind:str, payload:Dict[str,Any], created_by:str="system", max_attempts:int=5, delay_sec:int=0) -> int:
    ensure_tables()
    con = _con()
    now = _now()
    next_run = (datetime.datetime.utcnow() + datetime.timedelta(seconds=int(delay_sec))).isoformat() + "Z"
    con.execute(
        "INSERT INTO jobs(created_at_utc,updated_at_utc,created_by,kind,payload_json,status,attempts,max_attempts,next_run_utc,last_error) "
        "VALUES(?,?,?,?,?,?,?,?,?,?)",
        (now, now, created_by, kind, json.dumps(payload), "queued", 0, int(max_attempts), next_run, "")
    )
    con.commit()
    job_id = con.execute("SELECT last_insert_rowid()").fetchone()[0]
    con.close()
    log_event(int(job_id), "enqueued", kind)
    return int(job_id)

def list_jobs(status:Optional[str]=None, limit:int=200) -> List[Dict[str,Any]]:
    ensure_tables()
    con = _con()
    if status:
        rows = con.execute(
            "SELECT id,created_at_utc,updated_at_utc,created_by,kind,payload_json,status,attempts,max_attempts,next_run_utc,last_error "
            "FROM jobs WHERE status=? ORDER BY id DESC LIMIT ?",
            (status, int(limit))
        ).fetchall()
    else:
        rows = con.execute(
            "SELECT id,created_at_utc,updated_at_utc,created_by,kind,payload_json,status,attempts,max_attempts,next_run_utc,last_error "
            "FROM jobs ORDER BY id DESC LIMIT ?",
            (int(limit),)
        ).fetchall()
    con.close()
    out=[]
    for r in rows:
        out.append({
            "id":r[0],"created_at_utc":r[1],"updated_at_utc":r[2],"created_by":r[3],
            "kind":r[4],"payload":json.loads(r[5] or "{}"),"status":r[6],
            "attempts":r[7],"max_attempts":r[8],"next_run_utc":r[9],"last_error":r[10] or ""
        })
    return out

def get_job(job_id:int) -> Optional[Dict[str,Any]]:
    ensure_tables()
    con = _con()
    r = con.execute(
        "SELECT id,created_at_utc,updated_at_utc,created_by,kind,payload_json,status,attempts,max_attempts,next_run_utc,last_error "
        "FROM jobs WHERE id=?",
        (int(job_id),)
    ).fetchone()
    con.close()
    if not r:
        return None
    return {
        "id":r[0],"created_at_utc":r[1],"updated_at_utc":r[2],"created_by":r[3],
        "kind":r[4],"payload":json.loads(r[5] or "{}"),"status":r[6],
        "attempts":r[7],"max_attempts":r[8],"next_run_utc":r[9],"last_error":r[10] or ""
    }

def _set(job_id:int, **fields):
    con = _con()
    cols=[]
    vals=[]
    for k,v in fields.items():
        cols.append(f"{k}=?")
        vals.append(v)
    vals.append(int(job_id))
    con.execute(f"UPDATE jobs SET {','.join(cols)} WHERE id=?", vals)
    con.commit()
    con.close()

def cancel(job_id:int):
    _set(job_id, status="canceled", updated_at_utc=_now())
    log_event(job_id, "canceled", "")

def retry(job_id:int, delay_sec:int=0):
    job = get_job(job_id)
    if not job:
        return
    next_run = (datetime.datetime.utcnow() + datetime.timedelta(seconds=int(delay_sec))).isoformat() + "Z"
    _set(job_id, status="queued", next_run_utc=next_run, last_error="", updated_at_utc=_now())
    log_event(job_id, "retry", f"delay={delay_sec}")

def pop_due_job() -> Optional[Dict[str,Any]]:
    ensure_tables()
    con = _con()
    now = _now()
    r = con.execute(
        "SELECT id FROM jobs WHERE status='queued' AND next_run_utc <= ? ORDER BY id ASC LIMIT 1",
        (now,)
    ).fetchone()
    if not r:
        con.close()
        return None
    job_id = int(r[0])
    con.execute(
        "UPDATE jobs SET status='running', updated_at_utc=? WHERE id=? AND status='queued'",
        (now, job_id)
    )
    con.commit()
    con.close()
    job = get_job(job_id)
    if job:
        log_event(job_id, "started", job["kind"])
    return job

def mark_done(job_id:int):
    _set(job_id, status="done", updated_at_utc=_now())
    log_event(job_id, "done", "")

def mark_failed(job_id:int, err:str, retry_delay_sec:int):
    job = get_job(job_id)
    if not job:
        return
    attempts = int(job["attempts"]) + 1
    max_attempts = int(job["max_attempts"])
    if attempts >= max_attempts:
        _set(job_id, status="dead", attempts=attempts, last_error=err, updated_at_utc=_now())
        log_event(job_id, "dead", err[:4000])
        return
    next_run = (datetime.datetime.utcnow() + datetime.timedelta(seconds=int(retry_delay_sec))).isoformat() + "Z"
    _set(job_id, status="queued", attempts=attempts, last_error=err, next_run_utc=next_run, updated_at_utc=_now())
    log_event(job_id, "failed_retry", f"attempt={attempts} delay={retry_delay_sec}")
