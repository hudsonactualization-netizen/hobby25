import re, sys, pathlib

APP = pathlib.Path.cwd() / "app.py"
if not APP.exists():
    print("ERROR: app.py not found. Run from ~/growbiz_v3_stitched_demo/app")
    sys.exit(1)

s = APP.read_text(encoding="utf-8")

if re.search(r"def\s+get_db\s*\(", s):
    print("OK: get_db already exists. No changes needed.")
    sys.exit(0)

# Ensure sqlite3 import
if re.search(r"^\s*import\s+sqlite3\s*$", s, flags=re.M) is None:
    m = re.search(r"^from\s+flask\s+import[^\n]*\n", s, flags=re.M)
    if m:
        s = s[:m.end()] + "import sqlite3\n" + s[m.end():]
    else:
        s = "import sqlite3\n" + s

# Add DB_PATH + get_db() right after sqlite3 import
m2 = re.search(r"^\s*import\s+sqlite3\s*$", s, flags=re.M)
insert_at = m2.end() if m2 else 0

snippet = """

# --- DB helper (added by Part 20.1 hotfix) ---
DB_PATH = "data/control_panel.db"

def get_db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con
# --- end DB helper ---

"""

s = s[:insert_at] + snippet + s[insert_at:]

APP.write_text(s, encoding="utf-8")
print("OK: Added sqlite3 + get_db() helper.")
