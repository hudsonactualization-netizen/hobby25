# Part 56 uses require_role; provide fallback if project doesn't have it yet.
from __future__ import annotations
from functools import wraps
from flask import session, redirect, abort

ROLE_ORDER = {"user": 1, "staff": 2, "admin": 3}

def require_role(min_role: str, get_role_fn=None):
    def deco(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            email = (session.get("email") or "").strip().lower()
            if not email:
                return redirect("/login")
            role = "user"
            try:
                if get_role_fn:
                    role = (get_role_fn(email) or "user").strip().lower()
            except Exception:
                role = "user"
            if ROLE_ORDER.get(role, 1) < ROLE_ORDER.get(min_role, 1):
                abort(403)
            return fn(*args, **kwargs)
        return wrapper
    return deco
