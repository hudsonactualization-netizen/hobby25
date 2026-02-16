import os, sys
target = os.path.join(os.path.dirname(__file__), "services", "db.py")
marker = "# ---- Part 31: jobs queue ----"
with open(target, "r", encoding="utf-8") as f:
    s=f.read()
if marker in s:
    print("OK: Part 31 block already present in db.py")
    sys.exit(0)
append_path = os.path.join(os.path.dirname(__file__), "services", "_part31_db_append.txt")
with open(append_path, "r", encoding="utf-8") as f:
    block=f.read()
with open(target, "a", encoding="utf-8") as f:
    f.write("\n\n"+block+"\n")
print("✅ Appended Part 31 jobs block to db.py")
