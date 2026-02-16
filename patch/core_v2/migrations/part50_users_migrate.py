# Part 50 migration: PART50-20260213-7f17bf8d
from core_v2.services import db as dbs
def main():
    # ensure users table exists
    if hasattr(dbs, "ensure_users_table"):
        dbs.ensure_users_table()
        print("✅ Part50: users table ready (existing db module).")
    else:
        # if older db.py didn't have it, our patch adds it.
        try:
            dbs.ensure_users_table()
            print("✅ Part50: users table ready (patched).")
        except Exception as e:
            print("⚠️ Part50 migration: could not ensure users table:", e)
if __name__ == "__main__":
    main()
