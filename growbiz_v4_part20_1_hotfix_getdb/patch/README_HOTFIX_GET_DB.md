Part 20.1 Hotfix: get_db not defined

Fixes Internal Server Error on /admin/publish/jobs:
- Adds minimal SQLite get_db() helper + DB_PATH if missing.

Install:
1) Copy into app folder
2) Run: python apply_part20_1_hotfix_get_db.py
3) Restart growbiz
