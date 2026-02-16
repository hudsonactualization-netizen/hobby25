# Part 47: PART47-20260213-c894c805
from __future__ import annotations
import os, sqlite3, time, hashlib
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional, Dict, Any, Tuple

try:
    from . import db as dbs
    DB_PATH = dbs.DB_PATH
except Exception:
    DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "settings.db")

def _utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00","Z")

def _now_ts():
    return int(time.time())

def _hash(s: str) -> str:
    return hashlib.sha256((s or "").encode("utf-8")).hexdigest()[:16]

@dataclass
class RatePolicy:
    window_s: int = 60
    max_req: int = 60
    strike_threshold: int = 3
    block_minutes: int = 10

@dataclass
class LoginPolicy:
    window_s: int = 600
    max_fails: int = 8
    block_minutes: int = 20

DEFAULT_RATE = RatePolicy()
DEFAULT_LOGIN = LoginPolicy()

def _con():
    return sqlite3.connect(DB_PATH)

def ensure_tables():
    con = _con()
    try:
        con.execute("""
        CREATE TABLE IF NOT EXISTS security_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at_utc TEXT NOT NULL,
            kind TEXT NOT NULL,
            ip TEXT NOT NULL,
            actor TEXT,
            path TEXT,
            detail TEXT
        )""")
        con.execute("""
        CREATE TABLE IF NOT EXISTS blocked_ips (
            ip TEXT PRIMARY KEY,
            blocked_until_utc TEXT NOT NULL,
            reason TEXT,
            created_at_utc TEXT NOT NULL
        )""")
        con.execute("""
        CREATE TABLE IF NOT EXISTS rate_counters (
            key TEXT PRIMARY KEY,
            window_start_ts INTEGER NOT NULL,
            count INTEGER NOT NULL,
            strikes INTEGER NOT NULL
        )""")
        con.execute("""
        CREATE TABLE IF NOT EXISTS login_fails (
            key TEXT PRIMARY KEY,
            window_start_ts INTEGER NOT NULL,
            count INTEGER NOT NULL
        )""")
        con.commit()
    finally:
        con.close()

def log_event(kind: str, ip: str, actor: str="", path: str="", detail: str=""):
    con = _con()
    try:
        con.execute(
            "INSERT INTO security_events (created_at_utc, kind, ip, actor, path, detail) VALUES (?,?,?,?,?,?)",
            (_utc_now(), kind, ip or "", actor or "", path or "", detail or ""),
        )
        con.commit()
    finally:
        con.close()

def is_ip_blocked(ip: str) -> Tuple[bool, Optional[str]]:
    ensure_tables()
    con = _con()
    try:
        row = con.execute("SELECT blocked_until_utc, reason FROM blocked_ips WHERE ip=?", (ip,)).fetchone()
        if not row:
            return False, None
        until_utc, reason = row
        now_utc = _utc_now()
        if str(until_utc) > now_utc:
            return True, str(reason or "")
        con.execute("DELETE FROM blocked_ips WHERE ip=?", (ip,))
        con.commit()
        return False, None
    finally:
        con.close()

def unblock_ip(ip: str):
    ensure_tables()
    con = _con()
    try:
        con.execute("DELETE FROM blocked_ips WHERE ip=?", (ip,))
        con.commit()
    finally:
        con.close()

def _block_ip(ip: str, minutes: int, reason: str):
    ensure_tables()
    until_ts = _now_ts() + minutes * 60
    until_utc = datetime.fromtimestamp(until_ts, tz=timezone.utc).isoformat().replace("+00:00","Z")
    con = _con()
    try:
        con.execute(
            "INSERT OR REPLACE INTO blocked_ips (ip, blocked_until_utc, reason, created_at_utc) VALUES (?,?,?,?)",
            (ip, until_utc, reason, _utc_now()),
        )
        con.commit()
    finally:
        con.close()
    log_event("ip_block", ip, actor="system", path="", detail=f"{reason}; until={until_utc}")

def _bucket_path(path: str) -> str:
    p = (path or "/").split("?")[0]
    for prefix in ("/invoices", "/leads", "/book", "/ref", "/admin", "/api", "/status", "/health"):
        if p.startswith(prefix):
            return prefix
    return "/"

def check_rate_limit(ip: str, path: str, policy: RatePolicy = DEFAULT_RATE) -> Tuple[bool, str]:
    ensure_tables()
    blocked, reason = is_ip_blocked(ip)
    if blocked:
        return False, f"blocked: {reason or 'temporary'}"
    bucket = _bucket_path(path)
    key = f"ip:{ip}|b:{bucket}"
    now = _now_ts()
    con = _con()
    try:
        row = con.execute("SELECT window_start_ts, count, strikes FROM rate_counters WHERE key=?", (key,)).fetchone()
        if not row:
            con.execute("INSERT INTO rate_counters (key, window_start_ts, count, strikes) VALUES (?,?,?,?)", (key, now, 1, 0))
            con.commit()
            return True, "ok"
        w0, count, strikes = row
        if now - int(w0) > policy.window_s:
            strikes = max(0, int(strikes) - 1)
            con.execute("UPDATE rate_counters SET window_start_ts=?, count=?, strikes=? WHERE key=?", (now, 1, strikes, key))
            con.commit()
            return True, "ok"
        count = int(count) + 1
        strikes = int(strikes)
        if count > policy.max_req:
            strikes += 1
            con.execute("UPDATE rate_counters SET count=?, strikes=? WHERE key=?", (count, strikes, key))
            con.commit()
            log_event("rate_limit", ip, actor="", path=bucket, detail=f"count={count} strikes={strikes}")
            if strikes >= policy.strike_threshold:
                _block_ip(ip, policy.block_minutes, reason=f"rate_limit:{bucket}")
            return False, "rate_limited"
        con.execute("UPDATE rate_counters SET count=? WHERE key=?", (count, key))
        con.commit()
        return True, "ok"
    finally:
        con.close()

def record_login_fail(ip: str, email: str, policy: LoginPolicy = DEFAULT_LOGIN) -> Tuple[bool, str]:
    ensure_tables()
    blocked, reason = is_ip_blocked(ip)
    if blocked:
        return False, f"blocked: {reason or 'temporary'}"
    k = f"ip:{ip}|e:{_hash(email.lower().strip())}"
    now = _now_ts()
    con = _con()
    try:
        row = con.execute("SELECT window_start_ts, count FROM login_fails WHERE key=?", (k,)).fetchone()
        if not row:
            con.execute("INSERT INTO login_fails (key, window_start_ts, count) VALUES (?,?,?)", (k, now, 1))
            con.commit()
            log_event("login_fail", ip, actor=email, path="/login", detail="count=1")
            return True, "ok"
        w0, count = row
        if now - int(w0) > policy.window_s:
            con.execute("UPDATE login_fails SET window_start_ts=?, count=? WHERE key=?", (now, 1, k))
            con.commit()
            log_event("login_fail", ip, actor=email, path="/login", detail="count=1")
            return True, "ok"
        count = int(count) + 1
        con.execute("UPDATE login_fails SET count=? WHERE key=?", (count, k))
        con.commit()
        log_event("login_fail", ip, actor=email, path="/login", detail=f"count={count}")
        if count >= policy.max_fails:
            _block_ip(ip, policy.block_minutes, reason="login_bruteforce")
            return False, "blocked"
        return True, "ok"
    finally:
        con.close()

def admin_security_overview(limit: int=250) -> Dict[str, Any]:
    ensure_tables()
    con = _con()
    try:
        events = con.execute(
            "SELECT created_at_utc, kind, ip, actor, path, detail FROM security_events ORDER BY id DESC LIMIT ?",
            (int(limit),),
        ).fetchall()
        blocks = con.execute(
            "SELECT ip, blocked_until_utc, reason, created_at_utc FROM blocked_ips ORDER BY created_at_utc DESC LIMIT 200"
        ).fetchall()
        return {
            "events": [{"created_at_utc":e[0],"kind":e[1],"ip":e[2],"actor":e[3],"path":e[4],"detail":e[5]} for e in events],
            "blocks": [{"ip":b[0],"blocked_until_utc":b[1],"reason":b[2],"created_at_utc":b[3]} for b in blocks],
        }
    finally:
        con.close()
