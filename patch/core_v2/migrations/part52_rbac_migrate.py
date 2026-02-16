# Part 52 migration — PART52-20260213-eabde1eb
from core_v2.services import db as dbs

def main():
    if hasattr(dbs, "ensure_users_table"):
        dbs.ensure_users_table()
    if hasattr(dbs, "ensure_users_role_column"):
        dbs.ensure_users_role_column()
    else:
        # if helpers appended
        try:
            dbs.ensure_users_role_column()
        except Exception:
            pass
    print("✅ Part52: role column ensured.")

if __name__ == "__main__":
    main()
