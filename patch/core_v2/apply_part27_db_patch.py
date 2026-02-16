import io, os, sys

target = os.path.join(os.path.dirname(__file__), "services", "db.py")
block_marker = "# ---- Part 27: payments proofs ----"

with open(target, "r", encoding="utf-8") as f:
    s = f.read()

if block_marker in s:
    print("OK: Part 27 block already present in db.py")
    sys.exit(0)

append_path = os.path.join(os.path.dirname(__file__), "services", "_part27_db_append.txt")
with open(append_path, "r", encoding="utf-8") as f:
    block = f.read()

with open(target, "a", encoding="utf-8") as f:
    f.write("\n\n" + block + "\n")

print("✅ Appended Part 27 payments block to db.py")
