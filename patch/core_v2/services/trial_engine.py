# Part 57 Trial Engine — PART57-20260213-61fc2b4b

from datetime import datetime, timedelta, timezone
import sqlite3, os

try:
    from . import db as dbs
    DB_PATH = dbs.DB_PATH
except:
    DB_PATH = os.path.abspath(os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "settings.db"))

def ensure_tables():
    con = sqlite3.connect(DB_PATH)
    con.execute('''CREATE TABLE IF NOT EXISTS trials(
        email TEXT PRIMARY KEY,
        started_at_utc TEXT NOT NULL,
        ends_at_utc TEXT NOT NULL,
        status TEXT NOT NULL
    )''')
    con.commit()
    con.close()

def start_trial(email: str, days: int = 14):
    ensure_tables()
    now = datetime.now(timezone.utc)
    ends = now + timedelta(days=days)
    con = sqlite3.connect(DB_PATH)
    con.execute("INSERT OR REPLACE INTO trials(email, started_at_utc, ends_at_utc, status) VALUES (?,?,?,?)",
                (email.lower(), now.isoformat(), ends.isoformat(), "trial"))
    con.commit()
    con.close()

def check_trial(email: str):
    ensure_tables()
    con = sqlite3.connect(DB_PATH)
    row = con.execute("SELECT ends_at_utc, status FROM trials WHERE email=?",
                      (email.lower(),)).fetchone()
    con.close()
    if not row:
        return "none"
    ends = datetime.fromisoformat(row[0])
    if datetime.now(timezone.utc) > ends:
        return "expired"
    return row[1]

def reset_trial(email: str, days: int = 14):
    start_trial(email, days)
