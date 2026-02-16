import os, sys
target = os.path.join(os.path.dirname(__file__), "services", "db.py")
marker = "# ---- Part 29: users / auth ----"
with open(target, "r", encoding="utf-8") as f:
    s=f.read()
if marker in s:
    print("OK: Part 29 block already present in db.py")
    sys.exit(0)
append_path = os.path.join(os.path.dirname(__file__), "services", "_part29_db_append.txt")
with open(append_path, "r", encoding="utf-8") as f:
    block=f.read()
with open(target, "a", encoding="utf-8") as f:
    f.write("\n\n"+block+"\n")
print("✅ Appended Part 29 users/auth block to db.py")
