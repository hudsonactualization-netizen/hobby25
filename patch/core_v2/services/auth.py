from __future__ import annotations
from typing import Optional, Dict, Any
from werkzeug.security import generate_password_hash, check_password_hash
from . import db as dbs

def hash_pw(pw: str) -> str:
    return generate_password_hash(pw)

def verify_pw(pw: str, hashed: str) -> bool:
    try:
        return check_password_hash(hashed, pw)
    except Exception:
        return False

def create_user(email: str, password: str, role: str="user") -> str:
    email = (email or "").strip().lower()
    if not email or "@" not in email:
        raise ValueError("invalid email")
    if not password or len(password) < 8:
        raise ValueError("password too short (min 8)")
    return dbs.upsert_user(email=email, password_hash=hash_pw(password), role=role, status="active")

def authenticate(email: str, password: str) -> Optional[Dict[str, Any]]:
    email = (email or "").strip().lower()
    u = dbs.get_user(email)
    if not u or (u.get("status") != "active"):
        return None
    if verify_pw(password or "", u.get("password_hash","")):
        return u
    return None
