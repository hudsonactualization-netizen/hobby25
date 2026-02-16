#!/data/data/com.termux/files/usr/bin/python3
from __future__ import annotations
import sys, sqlite3
from pathlib import Path
from datetime import datetime
from werkzeug.security import generate_password_hash

ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "control_panel.db"

def now():
    return datetime.utcnow().isoformat() + "Z"

def ensure_tables(con: sqlite3.Connection):
    con.execute("""
      CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('admin','staff')),
        is_active INTEGER NOT NULL DEFAULT 1,
        created_at_utc TEXT NOT NULL
      )
    """)

def main():
    if len(sys.argv) < 3:
        print("Usage: python create_admin_user.py <email> <password> [role=admin|staff]")
        sys.exit(2)
    email = sys.argv[1].strip().lower()
    pw = sys.argv[2]
    role = (sys.argv[3].strip().lower() if len(sys.argv) >= 4 else "admin")
    if role not in ("admin","staff"):
        role = "admin"

    DB.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)
    ensure_tables(con)

    ph = generate_password_hash(pw)  # PBKDF2 (Werkzeug)
    try:
        con.execute("INSERT INTO users (email, password_hash, role, is_active, created_at_utc) VALUES (?,?,?,?,?)",
                    (email, ph, role, 1, now()))
        con.commit()
        print(f"✅ Created user: {email} role={role}")
    except sqlite3.IntegrityError:
        con.execute("UPDATE users SET password_hash=?, role=?, is_active=1 WHERE email=?",
                    (ph, role, email))
        con.commit()
        print(f"✅ Updated existing user: {email} role={role} (reactivated)")
    finally:
        con.close()

if __name__ == "__main__":
    main()
