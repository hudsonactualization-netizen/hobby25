# ===== Part 52 RBAC helpers — PART52-20260213-eabde1eb =====
import sqlite3

def _con_settings():
    return sqlite3.connect(DB_PATH)

def ensure_users_role_column():
    con = _con_settings()
    try:
        cols = [r[1] for r in con.execute("PRAGMA table_info(users)").fetchall()]
        if "role" not in cols:
            con.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'user'")
            con.commit()
    finally:
        con.close()

def list_users():
    ensure_users_table()
    ensure_users_role_column()
    con = _con_settings()
    try:
        rows = con.execute("SELECT email, role, created_at_utc, last_login_utc FROM users ORDER BY created_at_utc DESC").fetchall()
        return [{"email": r[0], "role": (r[1] or "user"), "created_at_utc": r[2], "last_login_utc": r[3]} for r in rows]
    finally:
        con.close()

def set_user_role(email: str, role: str):
    ensure_users_table()
    ensure_users_role_column()
    e = (email or "").strip().lower()
    if not e:
        raise ValueError("email required")
    r = (role or "user").strip().lower()
    if r not in ("user","staff","admin"):
        raise ValueError("invalid role")
    con = _con_settings()
    try:
        con.execute("UPDATE users SET role=? WHERE email=?", (r, e))
        con.commit()
    finally:
        con.close()
