# Part 44 migration: PART44-20260213-6f49dc35
import sqlite3, os

# detect CoreV2 db path via service if available
DB = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "settings.db")
try:
    from core_v2.services import db as dbs
    DB = dbs.DB_PATH
except Exception:
    pass

def colnames(con, table):
    rows = con.execute(f"PRAGMA table_info({table})").fetchall()
    return [r[1] for r in rows]

def ensure_workspace_col(con, table):
    try:
        cols = colnames(con, table)
    except Exception:
        return
    if "workspace_id" in cols:
        return
    con.execute(f"ALTER TABLE {table} ADD COLUMN workspace_id TEXT DEFAULT ''")
    con.commit()

def main():
    con = sqlite3.connect(DB)
    try:
        tables = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
        for t in ("invoices","leads","bookings"):
            if t in tables:
                ensure_workspace_col(con, t)
        print("✅ Part44 migration complete. DB:", DB)
    finally:
        con.close()

if __name__ == "__main__":
    main()
