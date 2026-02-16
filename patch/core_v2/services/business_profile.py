# Part 51 business profile: PART51-20260213-e302664f
from __future__ import annotations
import os, sqlite3, json
from datetime import datetime, timezone
from typing import Dict, Any, Optional

try:
    from . import db as dbs
    DB_PATH = dbs.DB_PATH
except Exception:
    DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "settings.db")
DB_PATH = os.path.abspath(DB_PATH)

def _utc_now():
    return datetime.now(timezone.utc).isoformat().replace("+00:00","Z")

def _con():
    return sqlite3.connect(DB_PATH)

def ensure_tables():
    con = _con()
    try:
        con.execute("""
        CREATE TABLE IF NOT EXISTS business_profiles (
            email TEXT PRIMARY KEY,
            business_name TEXT NOT NULL,
            whatsapp TEXT,
            category TEXT,
            primary_goal TEXT,
            created_at_utc TEXT NOT NULL,
            updated_at_utc TEXT NOT NULL
        )""")
        con.commit()
    finally:
        con.close()

def get_profile(email: str) -> Optional[Dict[str, Any]]:
    if not email:
        return None
    ensure_tables()
    e = email.strip().lower()
    con = _con()
    try:
        row = con.execute("""
            SELECT email, business_name, whatsapp, category, primary_goal, created_at_utc, updated_at_utc
            FROM business_profiles WHERE email=?
        """, (e,)).fetchone()
        if not row:
            return None
        keys = ["email","business_name","whatsapp","category","primary_goal","created_at_utc","updated_at_utc"]
        return dict(zip(keys, row))
    finally:
        con.close()

def upsert_profile(email: str, business_name: str, whatsapp: str="", category: str="", primary_goal: str="") -> Dict[str, Any]:
    ensure_tables()
    e = (email or "").strip().lower()
    if not e or "@" not in e:
        raise ValueError("Invalid email")
    bn = (business_name or "").strip()
    if not bn:
        raise ValueError("Business name required")
    now = _utc_now()
    con = _con()
    try:
        existing = con.execute("SELECT 1 FROM business_profiles WHERE email=?", (e,)).fetchone()
        if existing:
            con.execute("""
                UPDATE business_profiles
                SET business_name=?, whatsapp=?, category=?, primary_goal=?, updated_at_utc=?
                WHERE email=?
            """, (bn, whatsapp.strip(), category.strip(), primary_goal.strip(), now, e))
        else:
            con.execute("""
                INSERT INTO business_profiles (email, business_name, whatsapp, category, primary_goal, created_at_utc, updated_at_utc)
                VALUES (?,?,?,?,?,?,?)
            """, (e, bn, whatsapp.strip(), category.strip(), primary_goal.strip(), now, now))
        con.commit()
        return get_profile(e) or {"email": e, "business_name": bn}
    finally:
        con.close()
