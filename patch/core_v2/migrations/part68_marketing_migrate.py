# Part 68 migration — PART68-20260213-28fd5356
import sqlite3, os

DB = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "settings.db"))
con = sqlite3.connect(DB)
con.execute('''CREATE TABLE IF NOT EXISTS marketing_leads(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at_utc TEXT NOT NULL,
  email TEXT NOT NULL,
  name TEXT,
  business_type TEXT,
  ref_code TEXT,
  source TEXT,
  notes TEXT
)''')
con.commit()
con.close()
print("✅ marketing_leads table ready:", DB)
