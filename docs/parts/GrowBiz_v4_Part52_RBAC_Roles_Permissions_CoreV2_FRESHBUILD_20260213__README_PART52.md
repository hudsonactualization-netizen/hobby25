# GrowBiz v4 — Part 52 (FRESH BUILD) — RBAC Roles & Permissions (CoreV2)
Build ID: PART52-20260213-eabde1eb

Goal
Add **Role-Based Access Control** to CoreV2:
- roles: user, staff, admin
- decorators for route protection
- /admin/users page to manage roles
- harden /admin/* routes

New routes (:5800)
- GET  /admin/users
- POST /admin/users/<email>/role  (admin only)

Install
cd ~
termux-storage-get ~/GrowBiz_v4_Part52_RBAC_Roles_Permissions_CoreV2_FRESHBUILD_20260213.zip

cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch52
unzip -o ~/GrowBiz_v4_Part52_RBAC_Roles_Permissions_CoreV2_FRESHBUILD_20260213.zip -d ./_patch52
cp -r ./_patch52/patch/. .

python core_v2/migrations/part52_rbac_migrate.py
python core_v2/apply_part52_rbac.py

# restart core_v2
pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2

Sanity checks
- http://127.0.0.1:5800/__routes | grep admin/users
- Login as admin user -> /admin/users should open
- As normal user -> /admin/users should show 403
