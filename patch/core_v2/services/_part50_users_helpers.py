# Part 50 users helpers: PART50-20260213-7f17bf8d
from __future__ import annotations
import os, sqlite3, hashlib, secrets
from datetime import datetime, timezone
from typing import Optional, Dict, Any

# Existing DB_PATH should already be defined in this module; we fall back safely.
DB_PATH = globals().get("DB_PATH") or os.path.join(os.path.dirname(__file__), "..", "data", "settings.db")
DB_PATH = os.path.abspath(DB_PATH)

def _utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00","Z")

def _con():
    return sqlite3.connect(DB_PATH)

def ensure_users_table():
    con = _con()
    try:
        con.execute("""
        CREATE TABLE IF NOT EXISTS users (
            email TEXT PRIMARY KEY,
            pass_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            created_at_utc TEXT NOT NULL,
            last_login_utc TEXT
        )""")
        con.commit()
    finally:
        con.close()

def _pbkdf2_hash(password: str, salt: bytes) -> str:
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000)
    return dk.hex()

def make_password_hash(password: str) -> str:
    salt = secrets.token_bytes(16)
    return "pbkdf2_sha256$200000$" + salt.hex() + "$" + _pbkdf2_hash(password, salt)

def verify_password(password: str, stored: str) -> bool:
    try:
        algo, iters, salt_hex, digest = stored.split("$", 3)
        if algo != "pbkdf2_sha256":
            return False
        salt = bytes.fromhex(salt_hex)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, int(iters)).hex()
        return secrets.compare_digest(dk, digest)
    except Exception:
        return False

def get_user(email: str) -> Optional[Dict[str, Any]]:
    if not email:
        return None
    ensure_users_table()
    con = _con()
    try:
        row = con.execute("SELECT email, role, created_at_utc, last_login_utc FROM users WHERE email=?", (email.strip().lower(),)).fetchone()
        if not row:
            return None
        return {"email": row[0], "role": row[1], "created_at_utc": row[2], "last_login_utc": row[3]}
    finally:
        con.close()

def create_user(email: str, password: str, role: str="user") -> Dict[str, Any]:
    ensure_users_table()
    e = (email or "").strip().lower()
    if not e or "@" not in e:
        raise ValueError("Invalid email")
    if not password or len(password) < 8:
        raise ValueError("Password must be at least 8 characters")
    ph = make_password_hash(password)
    con = _con()
    try:
        con.execute("INSERT INTO users (email, pass_hash, role, created_at_utc, last_login_utc) VALUES (?,?,?,?,?)",
                    (e, ph, role or "user", _utc_now(), None))
        con.commit()
        return get_user(e) or {"email": e, "role": role}
    except sqlite3.IntegrityError:
        raise ValueError("User already exists")
    finally:
        con.close()

def authenticate(email: str, password: str) -> bool:
    ensure_users_table()
    e = (email or "").strip().lower()
    con = _con()
    try:
        row = con.execute("SELECT pass_hash FROM users WHERE email=?", (e,)).fetchone()
        if not row:
            return False
        ok = verify_password(password or "", row[0])
        if ok:
            con.execute("UPDATE users SET last_login_utc=? WHERE email=?", (_utc_now(), e))
            con.commit()
        return ok
    finally:
        con.close()
