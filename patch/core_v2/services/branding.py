# Part 61 DB helper
import sqlite3, os

DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", "settings.db"))

def ensure_branding():
    con = sqlite3.connect(DB_PATH)
    con.execute('''CREATE TABLE IF NOT EXISTS branding(
        scope TEXT PRIMARY KEY,
        brand_name TEXT NOT NULL,
        logo_url TEXT NOT NULL,
        accent TEXT NOT NULL,
        hide_watermark INTEGER NOT NULL
    )''')
    row = con.execute("SELECT scope FROM branding WHERE scope='global'").fetchone()
    if not row:
        con.execute("INSERT INTO branding(scope,brand_name,logo_url,accent,hide_watermark) VALUES (?,?,?,?,?)",
                    ("global","GrowBiz","", "#2563eb", 0))
    con.commit()
    con.close()

def get_branding(scope="global"):
    ensure_branding()
    con = sqlite3.connect(DB_PATH)
    r = con.execute("SELECT brand_name,logo_url,accent,hide_watermark FROM branding WHERE scope=?",
                    (scope,)).fetchone()
    con.close()
    if not r:
        return {"brand_name":"GrowBiz","logo_url":"","accent":"#2563eb","hide_watermark":0}
    return {"brand_name":r[0],"logo_url":r[1],"accent":r[2],"hide_watermark":int(r[3])}

def set_branding(brand_name, logo_url, accent, hide_watermark, scope="global"):
    ensure_branding()
    con = sqlite3.connect(DB_PATH)
    con.execute("INSERT OR REPLACE INTO branding(scope,brand_name,logo_url,accent,hide_watermark) VALUES (?,?,?,?,?)",
                (scope, brand_name, logo_url, accent, int(hide_watermark)))
    con.commit()
    con.close()
